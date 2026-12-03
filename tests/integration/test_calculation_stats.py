import pytest
from fastapi.testclient import TestClient

from app.database import engine
from app.models import Base
from main import app


def register_user(client, username, email, password="secret123"):
    response = client.post(
        "/register",
        json={"username": username, "email": email, "password": password},
    )
    assert response.status_code == 201
    return response.json()["access_token"]


@pytest.fixture
def client():
    """A client logged in as stats_alice, with empty tables at the start of each test."""
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with TestClient(app) as c:
        token = register_user(c, "stats_alice", "stats_alice@example.com")
        c.headers.update({"Authorization": f"Bearer {token}"})
        yield c


@pytest.fixture
def bob_client():
    with TestClient(app) as c:
        token = register_user(c, "stats_bob", "stats_bob@example.com")
        c.headers.update({"Authorization": f"Bearer {token}"})
        yield c


def create(client, a, b, calc_type):
    response = client.post("/calculations", json={"a": a, "b": b, "type": calc_type})
    assert response.status_code == 201


def test_stats_with_no_calculations(client):
    response = client.get("/calculations/stats")
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 0
    assert body["average_result"] is None
    assert body["by_type"]["Add"] == {"count": 0, "average_result": None}


def test_stats_count_and_average_my_calculations(client):
    create(client, 2, 3, "Add")      # 5
    create(client, 6, 3, "Divide")   # 2
    create(client, 4, 5, "Multiply") # 20
    body = client.get("/calculations/stats").json()
    assert body["total"] == 3
    assert body["average_result"] == pytest.approx(9.0)
    assert body["by_type"]["Add"] == {"count": 1, "average_result": 5.0}
    assert body["by_type"]["Divide"] == {"count": 1, "average_result": 2.0}


def test_stats_ignore_other_users_calculations(client, bob_client):
    create(client, 2, 3, "Add")
    create(bob_client, 9, 9, "Multiply")
    body = client.get("/calculations/stats").json()
    assert body["total"] == 1
    assert body["by_type"]["Multiply"]["count"] == 0


def test_stats_require_a_token():
    with TestClient(app) as anonymous:
        assert anonymous.get("/calculations/stats").status_code == 401
