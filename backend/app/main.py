from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import APIRouter, Depends, FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from app.auth import (
    CurrentUser,
    LoginRequest,
    SESSION_COOKIE,
    UserResponse,
    authenticate,
    clear_session_cookie,
    create_session,
    delete_session,
    get_username_from_token,
    set_session_cookie,
)
from app.ai import complete_chat
from app.board import get_board_for_user, put_board_for_user
from app.chat_service import handle_chat
from app.database import get_db
from app.db_init import init_database
from app.schemas import BoardDataSchema, ChatRequest, ChatResponse

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_database()
    yield


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:3000",
        "http://localhost:3000",
        "http://127.0.0.1:3001",
        "http://localhost:3001",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

auth_router = APIRouter(prefix="/api/auth", tags=["auth"])
board_router = APIRouter(prefix="/api/board", tags=["board"])
ai_router = APIRouter(prefix="/api/ai", tags=["ai"])


@auth_router.post("/login")
def login(
    body: LoginRequest, response: Response, db: Session = Depends(get_db)
) -> UserResponse:
    username = authenticate(db, body.username, body.password)
    if not username:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_session(username)
    set_session_cookie(response, token)
    return UserResponse(username=username)


@auth_router.post("/logout")
def logout(request: Request, response: Response) -> dict[str, str]:
    delete_session(request.cookies.get(SESSION_COOKIE))
    clear_session_cookie(response)
    return {"status": "ok"}


@auth_router.get("/me")
def me(request: Request, db: Session = Depends(get_db)) -> UserResponse:
    username = get_username_from_token(request.cookies.get(SESSION_COOKIE))
    if not username:
        raise HTTPException(status_code=401, detail="Not authenticated")

    from sqlalchemy import select

    from app.models import User

    if db.scalar(select(User).where(User.username == username)) is None:
        raise HTTPException(status_code=401, detail="Not authenticated")

    return UserResponse(username=username)


@board_router.get("")
def get_board(
    username: str = CurrentUser, db: Session = Depends(get_db)
) -> BoardDataSchema:
    return get_board_for_user(db, username)


@board_router.put("")
def put_board(
    body: BoardDataSchema,
    username: str = CurrentUser,
    db: Session = Depends(get_db),
) -> BoardDataSchema:
    return put_board_for_user(db, username, body)


@ai_router.post("/test")
def ai_test(_username: str = CurrentUser) -> dict[str, str]:
    reply = complete_chat([{"role": "user", "content": "What is 2+2?"}])
    return {"reply": reply}


@ai_router.post("/chat")
def ai_chat(
    body: ChatRequest,
    username: str = CurrentUser,
    db: Session = Depends(get_db),
) -> ChatResponse:
    return handle_chat(db, username, body)


app.include_router(auth_router)
app.include_router(board_router)
app.include_router(ai_router)

if (STATIC_DIR / "_next").is_dir():
    app.mount(
        "/_next",
        StaticFiles(directory=STATIC_DIR / "_next"),
        name="next_static",
    )


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


def _index_html() -> Path:
    return STATIC_DIR / "index.html"


@app.get("/")
def root() -> FileResponse:
    index = _index_html()
    if not index.is_file():
        raise HTTPException(status_code=404, detail="index.html not found")
    return FileResponse(index)


@app.get("/{path:path}")
def static_or_spa(path: str) -> FileResponse:
    file_path = STATIC_DIR / path
    if file_path.is_file():
        return FileResponse(file_path)

    index = _index_html()
    if index.is_file():
        return FileResponse(index)

    raise HTTPException(status_code=404, detail="Not found")
