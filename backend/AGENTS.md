# Backend

FastAPI application serving the PM MVP API and static frontend.

## Layout

```
backend/
  app/
    main.py       # FastAPI app, routes
  static/
    index.html    # Static files (hello world for Part 2; Kanban build in Part 3)
  tests/
    test_main.py
  pyproject.toml
```

## Routes

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/health` | Returns `{"status": "ok"}` |
| GET | `/` | Serves `static/index.html` |

## Run locally

```bash
cd backend
uv sync --group dev
uv run uvicorn app.main:app --reload --port 8000
```

## Tests

```bash
cd backend
uv run pytest
```

## Docker

Built from the repo root `Dockerfile`. Container runs uvicorn on port 8000.
