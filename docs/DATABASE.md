# Database schema — Kanban MVP

SQLite database for users, Kanban boards, and AI chat history.

## Overview

| Item | Value |
|------|-------|
| Engine | SQLite 3 |
| File path | `data/pm.db` (relative to repo root / container working dir) |
| ORM | SQLAlchemy (Part 6) |
| Created | On first app startup if file or tables are missing |
| Migrations | None for MVP — `create_all()` on startup |

## Entity relationship

```mermaid
erDiagram
    users ||--o{ boards : owns
    boards ||--|{ columns : has
    columns ||--o{ cards : contains
    boards ||--o{ chat_messages : has

    users {
        int id PK
        text username UK
        text password_hash
    }

    boards {
        int id PK
        int user_id FK
        text name
    }

    columns {
        text id PK
        int board_id FK
        text title
        int position
    }

    cards {
        text id PK
        text column_id FK
        text title
        text details
        int position
    }

    chat_messages {
        int id PK
        int board_id FK
        text role
        text content
        text created_at
    }
```

## Tables

### `users`

Stores credentials. MVP seeds one user; schema supports multiple.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Internal user ID |
| `username` | TEXT | NOT NULL, UNIQUE | Login name |
| `password_hash` | TEXT | NOT NULL | bcrypt hash (Part 6) |

**MVP seed:** `username = "user"`, password `"password"` (hashed at insert).

### `boards`

One board per user for MVP.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Board ID |
| `user_id` | INTEGER | NOT NULL, FK → `users.id`, UNIQUE | One board per user |
| `name` | TEXT | NOT NULL | Display name, e.g. `"My Board"` |

### `columns`

Fixed set of 5 columns per board. IDs are stable strings (match frontend).

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | TEXT | NOT NULL | e.g. `col-backlog` (frontend id) |
| `board_id` | INTEGER | NOT NULL, FK → `boards.id`, PK | Parent board |
| `title` | TEXT | NOT NULL | Column label (renamable) |
| `position` | INTEGER | NOT NULL | Left-to-right order (0–4) |

Primary key: `(board_id, id)` — same frontend column id per board.

**MVP seed titles:** Backlog, Discovery, In Progress, Review, Done.

Column IDs are never deleted or recreated — only `title` changes.

### `cards`

Cards belong to exactly one column. Order within a column is `position`.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | TEXT | NOT NULL | e.g. `card-1` (frontend id) |
| `board_id` | INTEGER | NOT NULL, FK → `boards.id`, PK | Parent board |
| `column_id` | TEXT | NOT NULL, FK → `columns.id` | Current column |
| `title` | TEXT | NOT NULL | Card heading |
| `details` | TEXT | NOT NULL DEFAULT `''` | Card body |
| `position` | INTEGER | NOT NULL | Order within column (0-based) |

Primary key: `(board_id, id)`. Foreign key: `(board_id, column_id)` → `columns(board_id, id)`.

Moving a card = update `column_id` and `position`. Deleting = row delete.

### `chat_messages`

Conversation history for AI sidebar (Part 9).

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Message ID |
| `board_id` | INTEGER | NOT NULL, FK → `boards.id` | Scoped to board |
| `role` | TEXT | NOT NULL | `"user"` or `"assistant"` |
| `content` | TEXT | NOT NULL | Message text |
| `created_at` | TEXT | NOT NULL | ISO 8601 UTC timestamp |

## Mapping: `BoardData` ↔ database

Frontend type (`frontend/src/lib/kanban.ts`):

```typescript
type Card = { id: string; title: string; details: string };
type Column = { id: string; title: string; cardIds: string[] };
type BoardData = { columns: Column[]; cards: Record<string, Card> };
```

### DB → `BoardData`

1. Load columns for board: `SELECT * FROM columns WHERE board_id = ? ORDER BY position`
2. Load cards for those columns: `SELECT * FROM cards WHERE column_id IN (...) ORDER BY column_id, position`
3. Build `cards` map: `{ [card.id]: { id, title, details } }`
4. Build `columns`: for each column row, set `cardIds` to card IDs in that column ordered by `position`

### `BoardData` → DB

Used by `PUT /api/board` (full board replace — simplest MVP approach in Part 6):

1. For each column in `board.columns` (by array index): upsert `columns` row (`id`, `title`, `position`)
2. For each card in `board.cards`: determine `column_id` from which column's `cardIds` contains the card ID; upsert `cards` row (`id`, `column_id`, `title`, `details`, `position` = index in `cardIds`)
3. Delete cards in DB for this board that are not in `board.cards`
4. Column rows are fixed (5 per board) — never deleted

### Example

See [example-board.json](./example-board.json) for the seed board JSON shape.

DB rows for that board (board_id = 1):

**columns**

| id | board_id | title | position |
|----|----------|-------|----------|
| col-backlog | 1 | Backlog | 0 |
| col-discovery | 1 | Discovery | 1 |
| col-progress | 1 | In Progress | 2 |
| col-review | 1 | Review | 3 |
| col-done | 1 | Done | 4 |

**cards** (sample)

| id | column_id | title | position |
|----|-----------|-------|----------|
| card-1 | col-backlog | Align roadmap themes | 0 |
| card-2 | col-backlog | Gather customer signals | 1 |
| card-3 | col-discovery | Prototype analytics view | 0 |
| ... | ... | ... | ... |

## Startup and seeding

On application startup (Part 6):

1. Create `data/` directory if missing
2. Run `create_all()` to create tables
3. If no users exist:
   - Insert user `user` with hashed password `password`
   - Create board for that user
   - Insert 5 columns with default titles and IDs
   - Insert seed cards from [example-board.json](./example-board.json)

## API shape (Part 6 preview)

| Method | Path | Body / response |
|--------|------|-----------------|
| GET | `/api/board` | Response: `BoardData` JSON |
| PUT | `/api/board` | Request body: `BoardData` JSON; replaces full board state |

Auth routes (Part 4) will switch from in-memory users to `users` table.

## Design decisions

| Decision | Rationale |
|----------|-----------|
| TEXT IDs for columns/cards | Matches frontend `BoardData`; no ID remapping on load |
| INTEGER IDs for users/boards/messages | Internal entities not exposed in frontend board JSON |
| `position` columns | Explicit ordering for drag-and-drop persistence |
| `column_id` on cards | Single source of truth for card location (not duplicated in a join table) |
| Full `PUT /api/board` | Simplest sync model for MVP; avoids many granular endpoints |
| One board per user | MVP constraint; `boards.user_id` UNIQUE enforces it |
| `data/pm.db` in repo root | Local file, created automatically; add `data/` to `.gitignore` |

## Out of scope (MVP)

- Migrations / Alembic
- Multiple boards per user
- Soft deletes
- Card edit history / audit log
- Full-text search

## Approval

Review this schema before Part 6 implementation. Confirm or request changes.
