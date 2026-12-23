"""Signup and login, end to end. Needs TEST_DB_CONFIG: a Postgres database for tests only."""
import os
from uuid import uuid4

import pytest

if not os.getenv("TEST_DB_CONFIG"):
    pytest.skip("TEST_DB_CONFIG is not set", allow_module_level=True)

# config.py reads these when it is imported.
os.environ["DB_CONFIG"] = os.environ["TEST_DB_CONFIG"]
os.environ["SECRET_KEY"] = "test-secret-that-is-only-for-tests"
os.environ["ALGORITHM"] = "HS256"

from datetime import datetime, timedelta, timezone

import jwt
from fastapi.testclient import TestClient

from main import app

SIGNUP = "mutation($u: String!, $p: String!) { createUser(username: $u, password: $p) { userId username } }"
LOGIN = "mutation($u: String!, $p: String!) { login(username: $u, password: $p) }"
CURRENT_USER = "{ currentUser { userId username } }"


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture
def user(client):
    credentials = {"u": f"user-{uuid4()}", "p": "correct horse"}
    body = run(client, SIGNUP, credentials)
    assert "errors" not in body
    return credentials, body["data"]["createUser"]


def run(client, query, variables=None, token=None):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    response = client.post("/graphql", json={"query": query, "variables": variables}, headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


def error(body):
    return body["errors"][0]["message"]


def test_home(client):
    assert client.get("/").json() == "Welcome Home"
    assert run(client, "{ home }")["data"]["home"] == "Welcome to CHATEULER!"


def test_signup_login_and_current_user(client, user):
    credentials, created = user
    token = run(client, LOGIN, credentials)["data"]["login"]
    assert run(client, CURRENT_USER, token=token)["data"]["currentUser"] == created


def test_duplicate_username(client, user):
    assert error(run(client, SIGNUP, user[0])) == "Username is already taken"


def test_wrong_password_and_unknown_user(client, user):
    assert error(run(client, LOGIN, {**user[0], "p": "wrong"})) == "Invalid credentials"
    assert error(run(client, LOGIN, {"u": f"nobody-{uuid4()}", "p": "x"})) == "Invalid credentials"


def test_current_user_rejects_bad_tokens(client, user):
    expired = jwt.encode(
        {"user_id": user[1]["userId"], "exp": datetime.now(timezone.utc) - timedelta(minutes=1)},
        os.environ["SECRET_KEY"], algorithm="HS256",
    )
    forged = jwt.encode({"user_id": user[1]["userId"]}, "some-other-secret", algorithm="HS256")
    for token in (None, "garbage", expired, forged):
        body = run(client, CURRENT_USER, token=token)
        assert error(body) == "User is not authenticated"
        assert body["data"] == {"currentUser": None}
