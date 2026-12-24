import jwt
import pytest

USER = {"email": "user@example.com", "password": "test-password"}


def test_create_user(client):
    """Sign-up returns the new user without the password."""
    response = client.post("/users", json=USER)

    assert response.status_code == 201
    assert response.json().keys() == {"id", "email", "created_at"}
    assert response.json()["email"] == USER["email"]


def test_create_user_duplicate_email(client):
    """A second sign-up with the same email is rejected."""
    first = client.post("/users", json=USER)
    second = client.post("/users", json=USER)

    assert first.status_code == 201
    assert second.status_code == 409


@pytest.mark.parametrize(
    "data",
    [
        {"email": "not-an-email", "password": "test-password"},
        {"email": "user@example.com", "password": "short"},
    ],
    ids=["invalid email", "short password"],
)
def test_create_user_invalid_input(client, data):
    """Invalid sign-up data is rejected."""
    response = client.post("/users", json=data)

    assert response.status_code == 422


def test_login_errors_look_the_same(client):
    """Wrong password and unknown email get the same response."""
    client.post("/users", json=USER)
    wrong_password = client.post(
        "/token", data={"username": USER["email"], "password": "wrong-password"}
    )
    unknown_email = client.post(
        "/token", data={"username": "nobody@example.com", "password": USER["password"]}
    )

    assert wrong_password.status_code == 401
    assert unknown_email.status_code == 401
    assert wrong_password.json() == unknown_email.json()


def test_read_current_user(client, auth_headers):
    """A logged-in user can read their own details."""
    response = client.get("/users/me", headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["email"] == "user@example.com"


def test_read_current_user_without_token(client):
    """A request without a token is rejected."""
    response = client.get("/users/me")

    assert response.status_code == 401


def test_read_current_user_with_forged_token(client, auth_headers):
    """A token signed with another key is rejected."""
    token = auth_headers["Authorization"].removeprefix("Bearer ")
    payload = jwt.decode(token, options={"verify_signature": False})
    forged = jwt.encode(payload, "x" * 32, algorithm="HS256")

    response = client.get("/users/me", headers={"Authorization": f"Bearer {forged}"})

    assert response.status_code == 401
