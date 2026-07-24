# Backend

FastAPI application serving the PM MVP API and static frontend.

## Layout

```
backend/
  app/
    main.py       # FastAPI app, routes, lifespan
    auth.py       # Session cookies, login helpers
    database.py   # SQLAlchemy engine and sessions
    models.py     # ORM models
    schemas.py    # Pydantic BoardData types
    board.py      # Board read/write logic
    seed.py       # DB seeding from example-board.json
    db_init.py    # create_all + seed on startup
  static/         # Next.js static export (generated)
  tests/
  pyproject.toml
```

## Routes

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/api/health` | No | Returns `{"status": "ok"}` |
| POST | `/api/auth/login` | No | Login; sets session cookie |
| POST | `/api/auth/logout` | No | Clears session |
| GET | `/api/auth/me` | No | Current user or 401 |
| GET | `/api/board` | Yes | Full board as `BoardData` JSON |
| PUT | `/api/board` | Yes | Replace full board state |
| POST | `/api/ai/test` | Yes | OpenRouter connectivity test (`2+2`) |
| POST | `/api/ai/chat` | Yes | Chat with board context; returns `{ reply, board }` |
| GET | `/` | No | Static frontend |

Demo credentials: `user` / `password` (stored in SQLite with bcrypt).

Database file: `data/pm.db` at repo root (created on startup).

OpenRouter: set `OPENROUTER_API_KEY` in repo root `.env`. Model: `openai/gpt-oss-120b`.

## Run locally

```bash
./scripts/build-frontend.sh
cd backend
uv sync --group dev
uv run uvicorn app.main:app --reload --port 8000
```

## Tests

```bash
cd backend
uv run pytest
```

Uses isolated temp SQLite DB per test via `tests/conftest.py`.

## Docker

Multi-stage `Dockerfile` at repo root. Copies `docs/example-board.json` for seed data.
