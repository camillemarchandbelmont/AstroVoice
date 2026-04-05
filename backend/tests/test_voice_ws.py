"""Tests for the voice WebSocket endpoint."""

from fastapi.testclient import TestClient

from app.main import app


def test_ws_ping_still_works():
    """Health check still works after adding WS route."""
    client = TestClient(app)
    response = client.get("/ping")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_ws_route_registered():
    """The /ws WebSocket route should be registered."""
    ws_routes = [r for r in app.routes if hasattr(r, "path") and r.path == "/ws"]
    assert len(ws_routes) == 1
