# Project Management MVP

Kanban board with AI chat assistant. Runs locally in Docker.

## Prerequisites

- Docker (recommended)
- For local development without Docker: Python 3.12+, [uv](https://docs.astral.sh/uv/), Node.js 22+

## Demo login

- Username: `user`
- Password: `password`

## Quick start (Docker)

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

Open http://localhost:8000 — sign in with the demo account to view the Kanban board.

Health check: http://localhost:8000/api/health

To stop:

```bash
./scripts/stop-mac.sh      # macOS
./scripts/stop-linux.sh    # Linux
scripts\stop-windows.bat   # Windows
```

Override the host port with `PM_PORT=8080 ./scripts/start-mac.sh`.

## Local development without Docker

Build the frontend and copy it into the backend static directory:

```bash
chmod +x scripts/build-frontend.sh
./scripts/build-frontend.sh
```

Then run the backend:

```bash
cd backend
uv sync --group dev
uv run pytest
uv run uvicorn app.main:app --reload --port 8000
```

Open http://localhost:8000, sign in, and use the Kanban board.

### AI connectivity test

With `OPENROUTER_API_KEY` in `.env` at the repo root:

```bash
# log in via browser first, then:
curl -b cookies.txt -c cookies.txt -X POST http://localhost:8000/api/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"username":"user","password":"password"}'
curl -b cookies.txt -X POST http://localhost:8000/api/ai/test
```

Response should include `"reply"` with the model answer (e.g. contains `4` for 2+2).

## Frontend-only development

Run the backend first (auth API on port 8000), then the frontend dev server:

```bash
# terminal 1
cd backend && uv run uvicorn app.main:app --reload --port 8000

# terminal 2
cd frontend && npm install && npm run dev
```

Open http://localhost:3000. API calls are proxied to the backend in dev mode.

## Tests

```bash
# Backend (run build-frontend.sh first for full coverage)
cd backend && uv run pytest

# Frontend unit tests
cd frontend && npm run test:unit

# Frontend E2E (requires: npx playwright install; starts backend + frontend)
cd frontend && npm run test:e2e
```

See `docs/PLAN.md` for the full implementation roadmap.
