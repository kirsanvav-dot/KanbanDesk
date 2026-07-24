from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from sqlalchemy import select

from app.models import Board, Column, User
from app.seed import hash_password, load_seed_board


def test_seed_creates_default_user_and_board(db_session, client) -> None:
    user = db_session.scalar(select(User).where(User.username == "user"))
    board = db_session.scalar(select(Board).where(Board.user_id == user.id))
    columns = db_session.scalars(select(Column).where(Column.board_id == board.id)).all()

    assert board.name == "My Board"
    assert len(columns) == 5


def test_get_board_returns_board_data_shape(client: TestClient) -> None:
    login = client.post(
        "/api/auth/login",
        json={"username": "user", "password": "password"},
    )
    response = client.get("/api/board", cookies=login.cookies)

    assert response.status_code == 200
    data = response.json()
    assert "columns" in data
    assert "cards" in data
    assert data["columns"][0]["cardIds"]


def test_put_board_persists_changes(client: TestClient) -> None:
    login = client.post(
        "/api/auth/login",
        json={"username": "user", "password": "password"},
    )
    cookies = login.cookies

    board = client.get("/api/board", cookies=cookies).json()
    board["columns"][0]["title"] = "Updated Backlog"
    board["cards"]["card-1"]["title"] = "Updated card title"

    put_response = client.put("/api/board", json=board, cookies=cookies)
    assert put_response.status_code == 200
    assert put_response.json()["columns"][0]["title"] == "Updated Backlog"

    get_response = client.get("/api/board", cookies=cookies)
    assert get_response.json()["columns"][0]["title"] == "Updated Backlog"
    assert get_response.json()["cards"]["card-1"]["title"] == "Updated card title"


def test_put_board_rejects_invalid_column_set(client: TestClient) -> None:
    login = client.post(
        "/api/auth/login",
        json={"username": "user", "password": "password"},
    )
    cookies = login.cookies
    board = client.get("/api/board", cookies=cookies).json()
    board["columns"] = board["columns"][:-1]

    response = client.put("/api/board", json=board, cookies=cookies)
    assert response.status_code == 400


def test_users_have_separate_boards(client: TestClient, db_session: Session) -> None:
    login = client.post(
        "/api/auth/login",
        json={"username": "user", "password": "password"},
    )
    cookies = login.cookies

    board = client.get("/api/board", cookies=cookies).json()
    board["columns"][0]["title"] = "User One Board"
    client.put("/api/board", json=board, cookies=cookies)

    seed_board = load_seed_board()
    other = User(username="other", password_hash=hash_password("password"))
    db_session.add(other)
    db_session.flush()
    other_board = Board(user_id=other.id, name="Other Board")
    db_session.add(other_board)
    db_session.flush()

    for index, column_data in enumerate(seed_board.columns):
        db_session.add(
            Column(
                board_id=other_board.id,
                id=column_data.id,
                title=column_data.title,
                position=index,
            )
        )
    db_session.flush()

    from app.seed import _apply_board_data

    _apply_board_data(db_session, other_board, seed_board)
    db_session.commit()

    other_login = client.post(
        "/api/auth/login",
        json={"username": "other", "password": "password"},
    )
    other_board_data = client.get("/api/board", cookies=other_login.cookies).json()

    assert other_board_data["columns"][0]["title"] == "Backlog"
    assert client.get("/api/board", cookies=cookies).json()["columns"][0]["title"] == "User One Board"
