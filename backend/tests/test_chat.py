import json

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.chat_service import build_messages
from app.models import ChatMessage
from app.schemas import BoardDataSchema, ChatHistoryMessage


def login(client: TestClient):
    return client.post(
        "/api/auth/login",
        json={"username": "user", "password": "password"},
    )


def test_build_messages_includes_board_json() -> None:
    board = BoardDataSchema(
        columns=[{"id": "col-backlog", "title": "Backlog", "cardIds": []}],
        cards={},
    )
    messages = build_messages(board, [], "Hello")

    assert messages[0]["role"] == "system"
    assert "col-backlog" in messages[0]["content"]
    assert messages[-1] == {"role": "user", "content": "Hello"}


def test_build_messages_includes_history() -> None:
    board = BoardDataSchema(columns=[], cards={})
    history = [
        ChatHistoryMessage(role="user", content="Hi"),
        ChatHistoryMessage(role="assistant", content="Hello"),
    ]
    messages = build_messages(board, history, "Add a card")

    assert messages[1]["content"] == "Hi"
    assert messages[2]["content"] == "Hello"
    assert messages[3]["content"] == "Add a card"


def test_handle_chat_applies_board_update(
    client: TestClient, db_session, monkeypatch: pytest.MonkeyPatch
) -> None:
    login_response = login(client)
    cookies = login_response.cookies
    board_before = client.get("/api/board", cookies=cookies).json()

    updated_board = json.loads(json.dumps(board_before))
    new_id = "card-ai-test"
    updated_board["cards"][new_id] = {
        "id": new_id,
        "title": "AI Task",
        "details": "Created by AI",
    }
    updated_board["columns"][0]["cardIds"].append(new_id)

    ai_payload = {
        "message": "Added a card to Backlog.",
        "board_update": updated_board,
    }

    monkeypatch.setattr(
        "app.chat_service.complete_structured_chat",
        lambda messages: json.dumps(ai_payload),
    )

    response = client.post(
        "/api/ai/chat",
        cookies=cookies,
        json={"message": "Add a card called AI Task to Backlog", "history": []},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["reply"] == "Added a card to Backlog."
    assert new_id in data["board"]["cards"]

    reloaded = client.get("/api/board", cookies=cookies).json()
    assert new_id in reloaded["cards"]

    messages = db_session.scalars(select(ChatMessage)).all()
    assert len(messages) == 2
    assert messages[0].role == "user"
    assert messages[1].role == "assistant"


def test_handle_chat_without_board_update(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    login_response = login(client)
    cookies = login_response.cookies
    board_before = client.get("/api/board", cookies=cookies).json()

    monkeypatch.setattr(
        "app.chat_service.complete_structured_chat",
        lambda messages: json.dumps(
            {"message": "Backlog has two cards.", "board_update": None}
        ),
    )

    response = client.post(
        "/api/ai/chat",
        cookies=cookies,
        json={"message": "How many cards are in Backlog?", "history": []},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["reply"] == "Backlog has two cards."
    assert data["board"] == board_before


def test_handle_chat_invalid_ai_json_does_not_corrupt_board(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    login_response = login(client)
    cookies = login_response.cookies
    board_before = client.get("/api/board", cookies=cookies).json()

    monkeypatch.setattr(
        "app.chat_service.complete_structured_chat",
        lambda messages: "not valid json",
    )

    response = client.post(
        "/api/ai/chat",
        cookies=cookies,
        json={"message": "Break things", "history": []},
    )

    assert response.status_code == 502
    board_after = client.get("/api/board", cookies=cookies).json()
    assert board_after == board_before


def test_ai_chat_requires_auth(client: TestClient) -> None:
    response = client.post(
        "/api/ai/chat",
        json={"message": "Hello", "history": []},
    )
    assert response.status_code == 401


def test_parse_invalid_structured_response() -> None:
    from app.ai import parse_structured_response

    with pytest.raises(HTTPException) as exc_info:
        parse_structured_response("{not-json")

    assert exc_info.value.status_code == 502
