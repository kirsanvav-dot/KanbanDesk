# Frontend — Kanban Studio

Next.js Kanban board with session-based login and persistent board state via the backend API.

## Tech stack

- **Next.js 16** (App Router) with **React 19** and **TypeScript**
- **Tailwind CSS v4** via `@import "tailwindcss"` in `globals.css`
- **@dnd-kit** (`core`, `sortable`, `utilities`) for drag and drop
- **Vitest** + **Testing Library** for unit/component tests (`src/**/*.test.{ts,tsx}`)
- **Playwright** for E2E tests (`tests/*.spec.ts`)

## Directory layout

```
frontend/
  src/
    app/           # Next.js App Router — layout, page, global styles
    components/    # Kanban UI, auth gate, login form
    lib/           # API client, board types, pure board logic
    test/          # Vitest setup
  tests/           # Playwright E2E specs + helpers
  public/          # Static assets
```

## Auth and persistence

- `fetchMe()` / `login()` / `logout()` — session auth (`src/lib/api.ts`)
- `fetchBoard()` / `saveBoard()` — `GET`/`PUT /api/board`
- `usePersistentBoard` — load board, debounced column renames, save on change
- Dev mode: `next.config.ts` rewrites `/api/*` to backend on port 8000

## Data model (`src/lib/kanban.ts`)

Normalized board structure:

| Type | Fields | Notes |
|------|--------|-------|
| `Card` | `id`, `title`, `details` | Content unit on the board |
| `Column` | `id`, `title`, `cardIds[]` | Fixed set of 5 columns; order of `cardIds` is card order |
| `BoardData` | `columns[]`, `cards` (Record) | Full board snapshot |

`initialData` seeds 5 columns (Backlog, Discovery, In Progress, Review, Done) with 8 sample cards.

Pure functions:

- `moveCard(columns, activeId, overId)` — reorder within a column or move across columns; returns new `Column[]` without mutating input
- `createId(prefix)` — client-side ID generator (`prefix-random+timestamp`)

## Components

| Component | File | Role |
|-----------|------|------|
| `AppGate` | `AppGate.tsx` | Auth gate: login form or board |
| `LoginForm` | `LoginForm.tsx` | Sign-in form |
| `KanbanBoard` | `KanbanBoard.tsx` | Board state, DnD, header with logout |
| `KanbanColumn` | `KanbanColumn.tsx` | Single column: droppable zone, rename, cards, add form |
| `KanbanCard` | `KanbanCard.tsx` | Sortable card with edit, delete |
| `KanbanCardPreview` | `KanbanCardPreview.tsx` | Static card shown in `DragOverlay` while dragging |
| `NewCardForm` | `NewCardForm.tsx` | Collapsible form to add a card |

## Entry point

`src/app/page.tsx` renders `<AppGate />`.

## Tests

### Unit (`npm run test:unit`)

- `src/lib/kanban.test.ts` — moveCard logic
- `src/components/KanbanBoard.test.tsx` — board interactions + edit
- `src/lib/api.test.ts` — board API client
- `src/components/LoginForm.test.tsx` — form validation
- `src/components/AppGate.test.tsx` — auth gating

### E2E (`npm run test:e2e`)

Playwright starts backend (port 8000) and frontend dev server (port 3000).

- `tests/auth.spec.ts` — login, logout, session persistence, invalid credentials
- `tests/kanban.spec.ts` — board features (after login)
- `tests/persistence.spec.ts` — reload persistence (add, edit, rename, drag)

## What is not implemented yet

- **AI chat sidebar**

Static export: `next.config.ts` has `output: 'export'`. Build via `scripts/build-frontend.sh` or Docker.

## Scripts

| Command | Purpose |
|---------|---------|
| `npm run dev` | Development server (proxy `/api` to backend) |
| `npm run build` | Production static build |
| `npm run test:unit` | Vitest |
| `npm run test:e2e` | Playwright |
| `npm run test:all` | Unit + E2E |
