from pydantic import BaseModel, Field


class CardSchema(BaseModel):
    id: str
    title: str
    details: str


class ColumnSchema(BaseModel):
    id: str
    title: str
    cardIds: list[str]


class BoardDataSchema(BaseModel):
    columns: list[ColumnSchema]
    cards: dict[str, CardSchema] = Field(default_factory=dict)


class ChatHistoryMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str
    history: list[ChatHistoryMessage] = Field(default_factory=list)


class ChatResponse(BaseModel):
    reply: str
    board: BoardDataSchema


class AIStructuredResponse(BaseModel):
    message: str
    board_update: BoardDataSchema | None = None
