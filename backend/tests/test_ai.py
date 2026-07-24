from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from app.ai import complete_chat


def test_complete_chat_without_api_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.setattr("app.ai._env_loaded", True)

    with pytest.raises(HTTPException) as exc_info:
        complete_chat([{"role": "user", "content": "What is 2+2?"}])

    assert exc_info.value.status_code == 503


def test_complete_chat_with_mocked_openrouter(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    monkeypatch.setattr("app.ai._env_loaded", True)

    mock_response = MagicMock()
    mock_response.is_success = True
    mock_response.json.return_value = {
        "choices": [{"message": {"content": "4"}}]
    }

    mock_client = MagicMock()
    mock_client.post.return_value = mock_response

    reply = complete_chat(
        [{"role": "user", "content": "What is 2+2?"}],
        client=mock_client,
    )

    assert reply == "4"
    mock_client.post.assert_called_once()
    call_kwargs = mock_client.post.call_args.kwargs
    assert call_kwargs["json"]["model"] == "openai/gpt-oss-120b"
    assert call_kwargs["headers"]["Authorization"] == "Bearer test-key"


def test_ai_test_endpoint_requires_auth(client: TestClient) -> None:
    response = client.post("/api/ai/test")
    assert response.status_code == 401


def test_ai_test_endpoint_returns_reply(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        "app.main.complete_chat",
        lambda messages: "The answer is 4.",
    )

    login = client.post(
        "/api/auth/login",
        json={"username": "user", "password": "password"},
    )
    response = client.post("/api/ai/test", cookies=login.cookies)

    assert response.status_code == 200
    assert response.json() == {"reply": "The answer is 4."}


def test_ai_test_endpoint_missing_key_returns_503(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.setattr("app.ai._env_loaded", True)

    login = client.post(
        "/api/auth/login",
        json={"username": "user", "password": "password"},
    )
    response = client.post("/api/ai/test", cookies=login.cookies)

    assert response.status_code == 503
    assert "not configured" in response.json()["detail"].lower()
    assert "OPENROUTER" not in response.text
