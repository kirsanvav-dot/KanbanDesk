import json
import os
from pathlib import Path

import httpx
from dotenv import load_dotenv
from fastapi import HTTPException

from app.schemas import AIStructuredResponse

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "openai/gpt-oss-120b"

_env_loaded = False


def repo_root() -> Path:
    return Path(__file__).resolve().parent.parent.parent


def load_env() -> None:
    global _env_loaded
    if _env_loaded:
        return
    load_dotenv(repo_root() / ".env")
    _env_loaded = True


def get_api_key() -> str | None:
    load_env()
    return os.environ.get("OPENROUTER_API_KEY")


def _post_chat(
    payload: dict,
    *,
    client: httpx.Client | None = None,
) -> str:
    api_key = get_api_key()
    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="OpenRouter API key not configured",
        )

    owns_client = client is None
    http = client or httpx.Client(timeout=60.0)

    try:
        response = http.post(
            OPENROUTER_URL,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json=payload,
        )
    finally:
        if owns_client:
            http.close()

    if not response.is_success:
        raise HTTPException(status_code=502, detail="AI request failed")

    data = response.json()
    content = data["choices"][0]["message"]["content"]
    if not isinstance(content, str):
        raise HTTPException(status_code=502, detail="Invalid AI response")
    return content


def complete_chat(
    messages: list[dict[str, str]],
    *,
    client: httpx.Client | None = None,
) -> str:
    return _post_chat({"model": MODEL, "messages": messages}, client=client)


def complete_structured_chat(
    messages: list[dict[str, str]],
    *,
    client: httpx.Client | None = None,
) -> str:
    return _post_chat(
        {
            "model": MODEL,
            "messages": messages,
            "response_format": {"type": "json_object"},
        },
        client=client,
    )


def parse_structured_response(content: str) -> AIStructuredResponse:
    try:
        data = json.loads(content)
        return AIStructuredResponse.model_validate(data)
    except (json.JSONDecodeError, ValueError) as error:
        raise HTTPException(
            status_code=502, detail="Invalid AI structured response"
        ) from error
