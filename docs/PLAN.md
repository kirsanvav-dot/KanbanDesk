# Project plan — Kanban MVP

High-level roadmap for the Project Management MVP. Each part has substeps (checkboxes), tests, and success criteria.

**Current status:** Part 1 in progress.

---

## Part 1: Plan

Document the project, describe the existing frontend, and get user approval before implementation.

### Substeps

- [x] Review root `AGENTS.md` and existing `frontend/` code
- [x] Create `frontend/AGENTS.md` describing the demo frontend
- [x] Enrich this document with detailed substeps, tests, and success criteria for Parts 2–10
- [ ] User reviews and approves this plan

### Tests

- No automated tests for this part (documentation only).

### Success criteria

- `frontend/AGENTS.md` accurately describes components, data model, tests, and gaps
- This plan is detailed enough for an agent to execute Parts 2–10 without ambiguity
- User explicitly approves before Part 2 begins

---

## Part 2: Scaffolding

Docker infrastructure, FastAPI backend skeleton, start/stop scripts. Confirm hello-world static page and a sample API call work locally and in Docker.

### Substeps

- [ ] Create `backend/pyproject.toml` (or `requirements.txt`) with FastAPI, uvicorn, httpx for tests
- [ ] Create `backend/app/main.py` with:
  - [ ] `GET /api/health` returning JSON `{"status": "ok"}`
  - [ ] Static file mount serving a minimal `backend/static/index.html` ("hello world")
  - [ ] Root `/` serves the static HTML
- [ ] Create `Dockerfile` (multi-stage optional; single stage is fine for MVP):
  - [ ] Install Node, build frontend placeholder or copy static hello HTML
  - [ ] Install Python deps via `uv`
  - [ ] Expose port (e.g. 8000), run uvicorn
- [ ] Create `.dockerignore` (exclude `node_modules`, `.git`, `__pycache__`, etc.)
- [ ] Create start/stop scripts in `scripts/`:
  - [ ] `start-mac.sh`, `start-linux.sh`, `start-windows.bat` (or `.ps1`)
  - [ ] `stop-mac.sh`, `stop-linux.sh`, `stop-windows.bat`
  - [ ] Scripts build image, run container, map port; stop scripts tear down container
- [ ] Add minimal root `README.md` with start/stop instructions

### Tests

- [ ] Backend unit test: `GET /api/health` returns 200
- [ ] Backend unit test: `GET /` returns HTML containing "hello" (or equivalent)
- [ ] Manual: run start script, open browser at `http://localhost:<port>/`, see hello page
- [ ] Manual: `curl http://localhost:<port>/api/health` returns JSON

### Success criteria

- `docker build` succeeds
- Start script brings up the app; stop script shuts it down cleanly
- Browser shows static hello page at `/`
- `/api/health` responds with 200 JSON

---

## Part 3: Add in Frontend

Build the Next.js frontend as static files and serve them from FastAPI at `/`.

### Substeps

- [ ] Configure `frontend/next.config.ts` with `output: 'export'` and `images: { unoptimized: true }` if needed
- [ ] Update Dockerfile build stage: `npm ci && npm run build` in `frontend/`, copy `out/` to backend static dir
- [ ] Update FastAPI to serve exported static files at `/` (SPA fallback: unknown paths serve `index.html` if needed)
- [ ] Ensure `/api/*` routes are registered before the static catch-all
- [ ] Verify asset paths (`/_next/static/...`) resolve correctly when served from FastAPI

### Tests

- [ ] Frontend unit tests still pass: `cd frontend && npm run test:unit`
- [ ] Frontend E2E tests pass against dev server: `cd frontend && npm run test:e2e`
- [ ] Integration: after Docker start, Playwright or manual check — board loads at `/`, 5 columns visible, add card works
- [ ] `curl /api/health` still works alongside static frontend

### Success criteria

- Kanban board demo visible at `/` when running via Docker/start script
- No regression in existing frontend unit or E2E tests
- API routes and static files coexist without conflict

---

## Part 4: Fake user sign-in

Require login with hardcoded credentials (`user` / `password`) before viewing the Kanban. Support logout.

### Substeps

- [ ] Backend: `POST /api/auth/login` — validate credentials, set HTTP-only session cookie (or signed token cookie)
- [ ] Backend: `POST /api/auth/logout` — clear session
- [ ] Backend: `GET /api/auth/me` — return current user or 401
- [ ] Backend: protect `/api/board/*` routes (added in Part 6) with auth dependency
- [ ] Backend: optionally redirect unauthenticated `/` requests to login page, or let frontend handle gating
- [ ] Frontend: login page/component with username/password form
- [ ] Frontend: store auth state (check `/api/auth/me` on load); show Kanban only when authenticated
- [ ] Frontend: logout button in header
- [ ] Seed default user `user` with password `password` in database or in-memory for MVP

### Tests

- [ ] Backend: login with valid credentials returns 200 and sets cookie
- [ ] Backend: login with invalid credentials returns 401
- [ ] Backend: `/api/auth/me` returns user when logged in, 401 when not
- [ ] Backend: protected endpoint returns 401 without session
- [ ] Frontend unit tests: login form validation, conditional render of board
- [ ] E2E: unauthenticated visit shows login; correct login shows board; logout returns to login

### Success criteria

- Cannot see Kanban without logging in as `user` / `password`
- Session persists across page reload
- Logout works and clears access to the board

---

## Part 5: Database modeling

Propose and document the SQLite schema for users and Kanban data. Get user sign-off before implementing.

### Substeps

- [ ] Create `docs/DATABASE.md` with schema description
- [ ] Define JSON schema or ERD for:
  - [ ] `users` — id, username, password_hash (support multiple users; MVP seeds one)
  - [ ] `boards` — id, user_id, name (one board per user for MVP)
  - [ ] `columns` — id, board_id, title, position (fixed 5 per board)
  - [ ] `cards` — id, column_id, title, details, position
  - [ ] `chat_messages` — id, board_id, role, content, created_at (for Part 9)
- [ ] Document how `BoardData` (frontend type) maps to/from DB rows
- [ ] Document DB file location (e.g. `data/pm.db`), creation on first run, seed data
- [ ] Save example board JSON in `docs/example-board.json`
- [ ] **User sign-off** on schema before Part 6

### Tests

- No implementation tests yet; schema review only.

### Success criteria

- `docs/DATABASE.md` is clear and complete
- Schema supports all MVP features (board CRUD, auth, chat history)
- User approves schema

---

## Part 6: Backend API

Implement SQLite persistence and Kanban CRUD API for the authenticated user.

### Substeps

- [ ] Add SQLAlchemy (or sqlite3) models matching approved schema
- [ ] DB init on startup: create tables if missing, seed default user and board
- [ ] `GET /api/board` — return full board as `BoardData` JSON for current user
- [ ] `PUT /api/board` — replace full board state (simplest MVP approach)
- [ ] Or granular endpoints if preferred:
  - [ ] `PATCH /api/columns/{id}` — rename
  - [ ] `POST /api/columns/{id}/cards` — create card
  - [ ] `PATCH /api/cards/{id}` — update title/details
  - [ ] `DELETE /api/cards/{id}` — delete card
  - [ ] `POST /api/cards/{id}/move` — move/reorder
- [ ] All board routes require authentication
- [ ] Return proper 404/403 for wrong user or missing resources

### Tests

- [ ] Unit tests for DB init and seed
- [ ] Unit tests for each API endpoint (use TestClient + temp SQLite DB)
- [ ] Test: new user gets empty or seeded board
- [ ] Test: board changes persist across requests
- [ ] Test: user A cannot access user B's board

### Success criteria

- All board operations work via API with pytest coverage
- Database file created automatically if absent
- API responses match frontend `BoardData` shape

---

## Part 7: Frontend + Backend

Wire the frontend to the backend API for a persistent Kanban board.

### Substeps

- [ ] Add API client module (`frontend/src/lib/api.ts`) — fetch wrapper with credentials
- [ ] On login: fetch board from `GET /api/board`, replace `initialData`
- [ ] On column rename, add/delete/move card: call API and update local state from response
- [ ] Add **card editing** UI (inline or modal) — required by MVP, missing from demo
- [ ] Debounce or flush column renames to API
- [ ] Loading and error states for initial fetch and mutations
- [ ] Optimistic updates optional; server response is source of truth on conflict
- [ ] Remove or gate `initialData` — only used as fallback during dev

### Tests

- [ ] Unit tests for API client (mock fetch)
- [ ] Component tests with mocked API
- [ ] E2E with full stack: login, add card, reload page — card still present
- [ ] E2E: drag card, reload — position persisted
- [ ] E2E: edit card title/details, reload — changes persisted
- [ ] E2E: rename column, reload — name persisted

### Success criteria

- Board state survives server restart and page reload
- All demo features (rename column, add/delete/move cards, edit card) work against API
- Frontend and backend tests pass

---

## Part 8: AI connectivity

Backend can call OpenRouter. Verify with a simple arithmetic test.

### Substeps

- [ ] Load `OPENROUTER_API_KEY` from `.env` (project root)
- [ ] Add `backend/app/ai.py` — OpenRouter client using model `openai/gpt-oss-120b`
- [ ] Add `POST /api/ai/test` (or internal test only) — send "What is 2+2?", return model response
- [ ] Handle missing API key gracefully with clear error
- [ ] Do not expose API key to frontend

### Tests

- [ ] Unit test with mocked OpenRouter response (no real API call in CI)
- [ ] Manual/integration test with real key: response contains "4" for 2+2
- [ ] Test: missing key returns 503 or 500 with safe message

### Success criteria

- Backend successfully calls OpenRouter when key is present
- Mocked tests pass in CI without network
- API key never appears in frontend or logs

---

## Part 9: AI with Kanban context

AI receives board JSON, user message, and conversation history. Returns structured output: chat reply and optional board update.

### Substeps

- [ ] Define Pydantic models for structured AI response, e.g.:
  - [ ] `message: str` — reply to user
  - [ ] `board_update: BoardData | null` — full or partial board replacement
- [ ] Add `POST /api/ai/chat` — body: `{ message, history[] }`; loads current board from DB
- [ ] System prompt: describe Kanban structure, allowed operations, column semantics
- [ ] Use OpenRouter structured outputs / JSON mode for reliable parsing
- [ ] If `board_update` present: validate and persist to DB, return updated board
- [ ] Store chat messages in `chat_messages` table
- [ ] Return `{ reply, board }` to frontend

### Tests

- [ ] Unit test: prompt includes board JSON
- [ ] Unit test: parsed structured response applied to DB correctly
- [ ] Unit test: invalid AI JSON handled without corrupting board
- [ ] Integration test (mocked AI): "Add a card called X to Backlog" returns board with new card
- [ ] Integration test (mocked AI): general question returns message only, board unchanged

### Success criteria

- AI responses are structured and parseable
- Board updates from AI persist correctly
- Conversation history is stored and sent on subsequent turns

---

## Part 10: AI chat sidebar

Beautiful sidebar UI for full AI chat. Kanban refreshes automatically when AI updates the board.

### Substeps

- [ ] Add `ChatSidebar` component — message list, input, send button
- [ ] Layout: board main area + collapsible/resizable sidebar (right side)
- [ ] Style per color scheme (purple submit, blue accents, navy headings)
- [ ] On send: `POST /api/ai/chat`, append user and assistant messages to UI
- [ ] On response with updated board: replace board state, re-render Kanban
- [ ] Loading indicator while AI responds; show errors inline
- [ ] Sidebar works alongside existing board interactions (drag, edit, etc.)

### Tests

- [ ] Component tests: render messages, send flow (mocked API)
- [ ] E2E: open sidebar, send message, see reply
- [ ] E2E (mocked or real AI): ask to create a card, board updates without manual refresh
- [ ] E2E: board drag-and-drop still works with sidebar open

### Success criteria

- Chat sidebar is functional and visually polished
- AI can create, edit, and move cards via structured output
- UI reflects AI board changes immediately
- All tests pass

---

## Architecture overview

```mermaid
flowchart TB
    subgraph docker [Docker Container]
        subgraph fastapi [FastAPI]
            Static["Static files /"]
            Auth["/api/auth/*"]
            Board["/api/board/*"]
            AI["/api/ai/*"]
        end
        SQLite[(SQLite pm.db)]
    end

    Browser[Browser] --> Static
    Browser --> Auth
    Browser --> Board
    Browser --> AI
    Board --> SQLite
    Auth --> SQLite
    AI --> SQLite
    AI --> OpenRouter[OpenRouter API]
```

## Key gaps in current frontend (to address in later parts)

| Gap | Addressed in |
|-----|--------------|
| No card editing | Part 7 |
| No auth | Part 4 |
| No API / persistence | Parts 6–7 |
| No AI sidebar | Part 10 |
| No static export | Part 3 |

## Approval

After reviewing this plan and `frontend/AGENTS.md`, confirm approval to proceed with Part 2.
