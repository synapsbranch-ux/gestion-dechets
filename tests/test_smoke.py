from fastapi.testclient import TestClient
from app.main import app


def test_health_and_frontend():
    client = TestClient(app)
    assert client.get("/health").status_code == 200
    assert client.get("/").status_code == 200


def test_login_and_members():
    client = TestClient(app)
    response = client.post("/api/auth/login", json={"email":"admin@coevad.ht", "password":"admin123"})
    assert response.status_code == 200
    assert client.get("/api/resources/members").status_code == 200
