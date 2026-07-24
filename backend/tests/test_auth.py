from fastapi.testclient import TestClient

from app.auth import SESSION_COOKIE, sessions
from app.main import app

client = TestClient(app)


def setup_function() -> None:
    sessions.clear()


def login(client: TestClient) -> None:
    response = client.post(
        "/api/auth/login",
        json={"username": "user", "password": "password"},
    )
    assert response.status_code == 200


def test_login_with_valid_credentials_sets_cookie(client: TestClient) -> None:
    response = client.post(
        "/api/auth/login",
        json={"username": "user", "password": "password"},
    )

    assert response.status_code == 200
    assert response.json() == {"username": "user"}
    assert SESSION_COOKIE in response.cookies


def test_login_with_invalid_credentials_returns_401(client: TestClient) -> None:
    response = client.post(
        "/api/auth/login",
        json={"username": "user", "password": "wrong"},
    )

    assert response.status_code == 401


def test_me_returns_user_when_logged_in(client: TestClient) -> None:
    login_response = client.post(
        "/api/auth/login",
        json={"username": "user", "password": "password"},
    )
    response = client.get("/api/auth/me", cookies=login_response.cookies)

    assert response.status_code == 200
    assert response.json() == {"username": "user"}


def test_me_returns_401_when_not_logged_in(client: TestClient) -> None:
    response = client.get("/api/auth/me")

    assert response.status_code == 401


def test_logout_clears_session(client: TestClient) -> None:
    login_response = client.post(
        "/api/auth/login",
        json={"username": "user", "password": "password"},
    )
    logout = client.post("/api/auth/logout", cookies=login_response.cookies)
    me = client.get("/api/auth/me", cookies=logout.cookies)

    assert logout.status_code == 200
    assert me.status_code == 401


def test_board_requires_authentication(client: TestClient) -> None:
    response = client.get("/api/board")

    assert response.status_code == 401


def test_board_returns_seed_data_for_authenticated_user(client: TestClient) -> None:
    login_response = client.post(
        "/api/auth/login",
        json={"username": "user", "password": "password"},
    )
    response = client.get("/api/board", cookies=login_response.cookies)

    assert response.status_code == 200
    data = response.json()
    assert len(data["columns"]) == 5
    assert data["columns"][0]["id"] == "col-backlog"
    assert "card-1" in data["cards"]
