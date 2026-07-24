from datetime import UTC, datetime

from sqlalchemy import ForeignKey, ForeignKeyConstraint, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String, nullable=False)

    board: Mapped["Board | None"] = relationship(back_populates="user")


class Board(Base):
    __tablename__ = "boards"
    __table_args__ = (UniqueConstraint("user_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)

    user: Mapped[User] = relationship(back_populates="board")
    columns: Mapped[list["Column"]] = relationship(back_populates="board")
    chat_messages: Mapped[list["ChatMessage"]] = relationship(back_populates="board")


class Column(Base):
    __tablename__ = "columns"

    board_id: Mapped[int] = mapped_column(
        ForeignKey("boards.id"), primary_key=True
    )
    id: Mapped[str] = mapped_column(String, primary_key=True)
    title: Mapped[str] = mapped_column(String, nullable=False)
    position: Mapped[int] = mapped_column(Integer, nullable=False)

    board: Mapped[Board] = relationship(back_populates="columns")
    cards: Mapped[list["Card"]] = relationship(back_populates="column")


class Card(Base):
    __tablename__ = "cards"
    __table_args__ = (
        ForeignKeyConstraint(
            ["board_id", "column_id"],
            ["columns.board_id", "columns.id"],
        ),
    )

    board_id: Mapped[int] = mapped_column(
        ForeignKey("boards.id"), primary_key=True
    )
    id: Mapped[str] = mapped_column(String, primary_key=True)
    column_id: Mapped[str] = mapped_column(String, nullable=False)
    title: Mapped[str] = mapped_column(String, nullable=False)
    details: Mapped[str] = mapped_column(Text, nullable=False, default="")
    position: Mapped[int] = mapped_column(Integer, nullable=False)

    column: Mapped[Column] = relationship(
        back_populates="cards",
        foreign_keys=[board_id, column_id],
    )


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    board_id: Mapped[int] = mapped_column(ForeignKey("boards.id"), nullable=False)
    role: Mapped[str] = mapped_column(String, nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[str] = mapped_column(String, nullable=False)

    board: Mapped[Board] = relationship(back_populates="chat_messages")

    @staticmethod
    def now_iso() -> str:
        return datetime.now(UTC).isoformat()
