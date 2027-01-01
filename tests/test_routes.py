from datetime import date
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from isell_usell.db import get_database
from isell_usell.main import app
from isell_usell.routes import users as users_route


class FakeCursor:
    def __init__(self, rows=None, one_row=None):
        self.rows = rows
        self.one_row = one_row
        self.executed = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False

    def execute(self, query, params=None):
        self.executed.append((query, params))

    def fetchall(self):
        return self.rows

    def fetchone(self):
        return self.one_row


class FakeConnection:
    def __init__(self, rows=None, one_row=None):
        self.fake_cursor = FakeCursor(rows=rows, one_row=one_row)
        self.committed = False

    def cursor(self):
        return self.fake_cursor

    def commit(self):
        self.committed = True


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def override_database():
    def apply(connection):
        app.dependency_overrides[get_database] = lambda: connection
        return connection

    yield apply
    app.dependency_overrides.clear()


def test_get_home(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {"Message": "Welcome To the App"}


def test_get_posts(client, override_database):
    post_id = uuid4()
    user_id = uuid4()
    connection = override_database(
        FakeConnection(
            rows=[
                {
                    "id": post_id,
                    "user_id": user_id,
                    "title": "Selling jacket",
                    "content": "Good condition",
                    "photo": "https://example.com/jacket.jpg",
                    "date_created": date(2026, 1, 2),
                }
            ]
        )
    )

    response = client.get("/posts/")

    assert response.status_code == 200
    assert response.json()[0]["title"] == "Selling jacket"
    assert len(connection.fake_cursor.executed) == 1


def test_get_posts_returns_404_when_empty(client, override_database):
    override_database(FakeConnection(rows=[]))

    response = client.get("/posts/")

    assert response.status_code == 404
    assert response.json()["detail"] == "Error: Could not retrieve the posts"


def test_get_users(client, override_database):
    user_id = uuid4()
    override_database(
        FakeConnection(
            rows=[{"id": user_id, "username": "buyer123", "date_created": date(2026, 1, 2)}]
        )
    )

    response = client.get("/users/")

    assert response.status_code == 200
    assert response.json() == [
        {"id": str(user_id), "username": "buyer123", "date_created": "2026-01-02"}
    ]


def test_get_users_returns_404_when_empty(client, override_database):
    override_database(FakeConnection(rows=[]))

    response = client.get("/users/")

    assert response.status_code == 404
    assert response.json()["detail"] == "Error: Could not obtain users"


def test_create_user(client, override_database, monkeypatch):
    user_id = uuid4()
    connection = override_database(
        FakeConnection(
            one_row={"id": user_id, "username": "seller123", "date_created": date(2026, 1, 2)}
        )
    )
    monkeypatch.setattr(users_route, "hash_password", lambda password: "hashed-password")

    response = client.post(
        "/users/",
        json={
            "first_name": "Sam",
            "last_name": "Seller",
            "email": "sam@example.com",
            "password": "a-secure-password",
            "username": "seller123",
        },
    )

    assert response.status_code == 201
    assert response.json() == {
        "id": str(user_id),
        "username": "seller123",
        "date_created": "2026-01-02",
    }
    assert connection.committed is True
    assert "INSERT INTO public.users" in connection.fake_cursor.executed[0][0]
    assert connection.fake_cursor.executed[0][1][-2] == "hashed-password"


def test_create_user_returns_500_when_insert_returns_no_row(
    client, override_database, monkeypatch
):
    connection = override_database(FakeConnection(one_row=None))
    monkeypatch.setattr(users_route, "hash_password", lambda password: "hashed-password")

    response = client.post(
        "/users/",
        json={
            "first_name": "Sam",
            "last_name": "Seller",
            "email": "sam@example.com",
            "password": "a-secure-password",
            "username": "seller123",
        },
    )

    assert response.status_code == 500
    assert response.json()["detail"] == "Error: Could not create the user"
    assert connection.committed is True


@pytest.mark.parametrize(
    "payload",
    [
        {
            "first_name": "",
            "last_name": "Seller",
            "email": "sam@example.com",
            "password": "a-secure-password",
            "username": "seller123",
        },
        {
            "first_name": "Sam",
            "last_name": "Seller",
            "email": "not-an-email",
            "password": "a-secure-password",
            "username": "seller123",
        },
        {
            "first_name": "Sam",
            "last_name": "Seller",
            "email": "sam@example.com",
            "password": "too-short",
            "username": "seller123",
        },
    ],
)
def test_create_user_rejects_invalid_payload(client, payload):
    response = client.post("/users/", json=payload)

    assert response.status_code == 422


@pytest.mark.parametrize(
    "payload",
    [
        {"content": "A description", "photo": "photo.jpg"},
        {"title": "A title", "photo": "photo.jpg"},
        {"title": "A title", "content": "A description"},
    ],
)
def test_create_post_rejects_invalid_payload(client, payload):
    response = client.post("/posts/", json=payload)

    assert response.status_code == 422
