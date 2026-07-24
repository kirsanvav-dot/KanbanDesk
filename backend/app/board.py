from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Board, Card, Column, User
from app.schemas import BoardDataSchema, CardSchema, ColumnSchema
from app.seed import _apply_board_data


def get_user_board(db: Session, username: str) -> Board:
    user = db.scalar(select(User).where(User.username == username))
    if user is None:
        raise HTTPException(status_code=401, detail="Not authenticated")

    board = db.scalar(select(Board).where(Board.user_id == user.id))
    if board is None:
        raise HTTPException(status_code=404, detail="Board not found")

    return board


def board_to_schema(db: Session, board: Board) -> BoardDataSchema:
    columns = db.scalars(
        select(Column).where(Column.board_id == board.id).order_by(Column.position)
    ).all()

    if not columns:
        return BoardDataSchema(columns=[], cards={})

    cards = db.scalars(
        select(Card)
        .where(Card.board_id == board.id)
        .order_by(Card.column_id, Card.position)
    ).all()

    cards_by_id = {
        card.id: CardSchema(id=card.id, title=card.title, details=card.details)
        for card in cards
    }

    cards_by_column: dict[str, list[str]] = {
        column.id: [] for column in columns
    }
    for card in cards:
        cards_by_column[card.column_id].append(card.id)

    return BoardDataSchema(
        columns=[
            ColumnSchema(
                id=column.id,
                title=column.title,
                cardIds=cards_by_column[column.id],
            )
            for column in columns
        ],
        cards=cards_by_id,
    )


def get_board_for_user(db: Session, username: str) -> BoardDataSchema:
    board = get_user_board(db, username)
    return board_to_schema(db, board)


def put_board_for_user(
    db: Session, username: str, data: BoardDataSchema
) -> BoardDataSchema:
    board = get_user_board(db, username)
    _validate_board_data(db, board, data)
    _apply_board_data(db, board, data)
    db.commit()
    return board_to_schema(db, board)


def _validate_board_data(
    db: Session, board: Board, data: BoardDataSchema
) -> None:
    existing_column_ids = set(
        db.scalars(select(Column.id).where(Column.board_id == board.id)).all()
    )
    incoming_column_ids = {column.id for column in data.columns}

    if incoming_column_ids != existing_column_ids:
        raise HTTPException(status_code=400, detail="Invalid column set")

    for column in data.columns:
        for card_id in column.cardIds:
            card = data.cards.get(card_id)
            if card is None or card.id != card_id:
                raise HTTPException(
                    status_code=400, detail=f"Missing card data for {card_id}"
                )

    for card_id in data.cards:
        if not any(card_id in column.cardIds for column in data.columns):
            raise HTTPException(
                status_code=400, detail=f"Card {card_id} is not placed in a column"
            )
