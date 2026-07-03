# Project Management MVP

Kanban board with AI chat assistant. Runs locally in Docker.

## Prerequisites

- Docker
- For local development without Docker: Python 3.12+ and [uv](https://docs.astral.sh/uv/)

## Quick start

**macOS**

```bash
chmod +x scripts/start-mac.sh scripts/stop-mac.sh
./scripts/start-mac.sh
```

**Linux**

```bash
chmod +x scripts/start-linux.sh scripts/stop-linux.sh
./scripts/start-linux.sh
```

**Windows**

```bat
scripts\start-windows.bat
```

Open http://localhost:8000 — you should see the hello world page.

Health check: http://localhost:8000/api/health

To stop:

```bash
./scripts/stop-mac.sh      # macOS
./scripts/stop-linux.sh    # Linux
scripts\stop-windows.bat   # Windows
```

Override the host port with `PM_PORT=8080 ./scripts/start-mac.sh`.

## Backend development

```bash
cd backend
uv sync --group dev
uv run pytest
uv run uvicorn app.main:app --reload --port 8000
```

## Frontend development

```bash
cd frontend
npm install
npm run dev
```

See `docs/PLAN.md` for the full implementation roadmap.
