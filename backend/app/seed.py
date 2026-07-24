import json
from pathlib import Path

import bcrypt
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import backend_dir, repo_root
from app.models import Board, Card, Column, User
from app.schemas import BoardDataSchema


def seed_board_path() -> Path:
    candidates = [
        repo_root() / "docs" / "example-board.json",
        backend_dir() / "seed_board.json",
    ]
    for path in candidates:
        if path.is_file():
            return path
    raise FileNotFoundError("Seed board JSON not found")


def load_seed_board() -> BoardDataSchema:
    with seed_board_path().open(encoding="utf-8") as file:
        return BoardDataSchema.model_validate(json.load(file))


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode(), password_hash.encode())


def seed_database(db: Session) -> None:
    if db.scalar(select(User.id).limit(1)) is not None:
        return

    user = User(username="user", password_hash=hash_password("password"))
    db.add(user)
    db.flush()

    board = Board(user_id=user.id, name="My Board")
    db.add(board)
    db.flush()

    seed_board = load_seed_board()
    _apply_board_data(db, board, seed_board)
    db.commit()


def _apply_board_data(db: Session, board: Board, data: BoardDataSchema) -> None:
    existing_columns = {
        column.id: column
        for column in db.scalars(
            select(Column).where(Column.board_id == board.id)
        ).all()
    }

    for index, column_data in enumerate(data.columns):
        column = existing_columns.get(column_data.id)
        if column is None:
            column = Column(
                board_id=board.id,
                id=column_data.id,
                title=column_data.title,
                position=index,
            )
            db.add(column)
        else:
            column.title = column_data.title
            column.position = index

    db.flush()

    existing_cards = {
        card.id: card
        for card in db.scalars(select(Card).where(Card.board_id == board.id)).all()
    }

    incoming_card_ids: set[str] = set()

    for column_data in data.columns:
        for position, card_id in enumerate(column_data.cardIds):
            card_data = data.cards.get(card_id)
            if card_data is None:
                continue
            incoming_card_ids.add(card_id)
            card = existing_cards.get(card_id)
            if card is None:
                db.add(
                    Card(
                        id=card_data.id,
                        board_id=board.id,
                        column_id=column_data.id,
                        title=card_data.title,
                        details=card_data.details,
                        position=position,
                    )
                )
            else:
                card.column_id = column_data.id
                card.title = card_data.title
                card.details = card_data.details
                card.position = position

    for card_id, card in existing_cards.items():
        if card_id not in incoming_card_ids:
            db.delete(card)
