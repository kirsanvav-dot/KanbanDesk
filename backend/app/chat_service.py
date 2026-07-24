from sqlalchemy.orm import Session

from app.ai import complete_structured_chat, parse_structured_response
from app.board import get_board_for_user, get_user_board, put_board_for_user
from app.models import ChatMessage
from app.schemas import (
    BoardDataSchema,
    ChatHistoryMessage,
    ChatRequest,
    ChatResponse,
)

SYSTEM_PROMPT = """You are a Kanban board assistant for a single project board.

The current board state is JSON below. Column ids are fixed and must not change:
col-backlog, col-discovery, col-progress, col-review, col-done.

You may rename columns, add/edit/delete/move cards. New card ids should look like card-<short-id>.
When the user asks to change the board, return the complete updated board in board_update.
When no board change is needed, set board_update to null.

Respond with JSON only:
{{"message": "your reply to the user", "board_update": null}}
or
{{"message": "your reply", "board_update": {{"columns": [...], "cards": {{...}}}}}}

Current board:
{board_json}
"""


def build_messages(
    board: BoardDataSchema,
    history: list[ChatHistoryMessage],
    message: str,
) -> list[dict[str, str]]:
    messages: list[dict[str, str]] = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT.format(board_json=board.model_dump_json()),
        }
    ]

    for item in history:
        if item.role not in {"user", "assistant"}:
            continue
        messages.append({"role": item.role, "content": item.content})

    messages.append({"role": "user", "content": message})
    return messages


def store_chat_message(
    db: Session, board_id: int, role: str, content: str
) -> None:
    db.add(
        ChatMessage(
            board_id=board_id,
            role=role,
            content=content,
            created_at=ChatMessage.now_iso(),
        )
    )


def handle_chat(
    db: Session,
    username: str,
    request: ChatRequest,
) -> ChatResponse:
    board_entity = get_user_board(db, username)
    board = get_board_for_user(db, username)

    messages = build_messages(board, request.history, request.message)
    raw_response = complete_structured_chat(messages)
    parsed = parse_structured_response(raw_response)

    if parsed.board_update is not None:
        board = put_board_for_user(db, username, parsed.board_update)
    else:
        board = get_board_for_user(db, username)

    store_chat_message(db, board_entity.id, "user", request.message)
    store_chat_message(db, board_entity.id, "assistant", parsed.message)
    db.commit()

    return ChatResponse(reply=parsed.message, board=board)
