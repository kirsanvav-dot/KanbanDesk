import pytest
from fastapi.testclient import TestClient

from app.main import STATIC_DIR


def _require_static_export() -> None:
    if not (STATIC_DIR / "index.html").is_file():
        pytest.skip("Run scripts/build-frontend.sh to build the static export")


def test_health_returns_ok(client: TestClient) -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_root_returns_html(client: TestClient) -> None:
    _require_static_export()
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


def test_health_works_alongside_static_frontend(client: TestClient) -> None:
    _require_static_export()
    health = client.get("/api/health")
    root = client.get("/")
    assert health.status_code == 200
    assert root.status_code == 200


def test_next_static_assets_when_built(client: TestClient) -> None:
    _require_static_export()
    next_dir = STATIC_DIR / "_next"
    if not next_dir.is_dir():
        pytest.skip("Frontend static export not built")

    index = client.get("/")
    assert "Kanban Studio" in index.text

    assets = list(next_dir.rglob("*.js"))
    assert assets, "Expected at least one JS bundle in _next"
    rel_path = assets[0].relative_to(STATIC_DIR).as_posix()
    response = client.get(f"/{rel_path}")
    assert response.status_code == 200
