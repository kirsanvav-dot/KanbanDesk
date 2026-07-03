# Frontend — Kanban Studio

Client-only Next.js demo of a single-board Kanban workspace. All board state lives in React memory; there is no API, auth, or persistence yet.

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
    components/    # Kanban UI components
    lib/           # Data types, initial seed data, pure board logic
    test/          # Vitest setup
  tests/           # Playwright E2E specs
  public/          # Static assets
```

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
| `KanbanBoard` | `KanbanBoard.tsx` | Root board: owns `BoardData` state, wires DnD context, header, column grid |
| `KanbanColumn` | `KanbanColumn.tsx` | Single column: droppable zone, inline title rename, card list, add-card form |
| `KanbanCard` | `KanbanCard.tsx` | Sortable card with title, details, delete button |
| `KanbanCardPreview` | `KanbanCardPreview.tsx` | Static card shown in `DragOverlay` while dragging |
| `NewCardForm` | `NewCardForm.tsx` | Collapsible form to add a card (title required, details optional) |

### State flow

`KanbanBoard` holds `board: BoardData` and `activeCardId` in `useState`. Handlers update board immutably:

- `handleDragEnd` → `moveCard`
- `handleRenameColumn` → map column titles
- `handleAddCard` → `createId`, append to `cards` and column `cardIds`
- `handleDeleteCard` → remove from `cards` and column `cardIds`

No context, no external store, no side effects.

### Drag and drop

- `DndContext` with `PointerSensor` (6px activation distance), `closestCorners` collision detection
- Columns are droppable (`useDroppable`); cards are sortable (`useSortable` + `SortableContext`)
- `DragOverlay` renders `KanbanCardPreview` for the active card

## Styling

CSS variables in `globals.css` match the project color scheme:

- `--accent-yellow` `#ecad0a`
- `--primary-blue` `#209dd7`
- `--secondary-purple` `#753991` (submit buttons)
- `--navy-dark` `#032147`
- `--gray-text` `#888888`

Fonts: **Space Grotesk** (display) and **Manrope** (body) via `next/font/google` in `layout.tsx`.

## Entry point

`src/app/page.tsx` renders `<KanbanBoard />` as the sole page at `/`.

## Tests

### Unit (`npm run test:unit`)

- `src/lib/kanban.test.ts` — 3 tests for `moveCard` (reorder, cross-column, drop to column)
- `src/components/KanbanBoard.test.tsx` — 3 tests (5 columns render, rename, add/remove card)

### E2E (`npm run test:e2e`)

Playwright starts `next dev` on port 3000 automatically.

- Board loads with 5 columns
- Add card via form
- Drag card between columns (mouse simulation)

Run all: `npm run test:all`.

## What is not implemented yet

These are required by the full MVP but absent from this demo:

- **Card editing** — cards can be added and deleted, but title/details cannot be edited in place
- **Authentication** — no login/logout
- **Backend API** — no fetch calls; state resets on page reload
- **Persistence** — no database or local storage
- **AI chat sidebar** — not present
- **Static export config** — `next.config.ts` has no `output: 'export'` (needed when FastAPI serves the build)

## Scripts

| Command | Purpose |
|---------|---------|
| `npm run dev` | Development server |
| `npm run build` | Production build |
| `npm run start` | Serve production build |
| `npm run lint` | ESLint |
| `npm run test:unit` | Vitest |
| `npm run test:e2e` | Playwright |
| `npm run test:all` | Unit + E2E |

## Conventions for future work

- Keep board types in `src/lib/kanban.ts`; extend types there before touching components
- Prefer pure functions for board mutations (testable without React)
- Use `data-testid` on columns (`column-{id}`) and cards (`card-{id}`) for tests
- Match existing Tailwind patterns and CSS variable usage when adding UI
