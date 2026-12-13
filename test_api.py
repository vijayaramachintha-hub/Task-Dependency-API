
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from database import Base, get_db


@pytest.fixture
def client():

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    TestingSession = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine
    )

    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as c:
        yield c

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_create_task(client):

    response = client.post(
        "/tasks",
        json={"title": "Learn Java"}
    )

    assert response.status_code == 201


def test_valid_dependency(client):

    a = client.post(
        "/tasks",
        json={"title": "Task A"}
    ).json()

    b = client.post(
        "/tasks",
        json={"title": "Task B"}
    ).json()

    response = client.post(
        f"/tasks/{b['id']}/dependencies/{a['id']}"
    )

    assert response.status_code == 201


def test_circular_dependency(client):

    a = client.post(
        "/tasks",
        json={"title": "Task A"}
    ).json()

    b = client.post(
        "/tasks",
        json={"title": "Task B"}
    ).json()

    client.post(
        f"/tasks/{b['id']}/dependencies/{a['id']}"
    )

    response = client.post(
        f"/tasks/{a['id']}/dependencies/{b['id']}"
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Circular dependency detected"


