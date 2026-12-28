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


def test_create_user_email_ignores_case(client):
    """The same email in other casing is already registered."""
    first = client.post("/users", json=USER)
    second = client.post("/users", json={**USER, "email": "User@Example.com"})

    assert first.status_code == 201
    assert second.status_code == 409


@pytest.mark.parametrize(
    "data",
    [
        {"email": "not-an-email", "password": "test-password"},
        {"email": "user@example.com", "password": "short"},
        {"email": "user@example.com", "password": "a" * 129},
    ],
    ids=["invalid email", "short password", "long password"],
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


def test_login_email_ignores_case(client):
    """Login works with the email in any casing."""
    client.post("/users", json=USER)
    response = client.post(
        "/token", data={"username": "User@Example.com", "password": USER["password"]}
    )

    assert response.status_code == 200


def test_login_email_with_nul(client):
    """An email with a NUL character is treated as unknown."""
    response = client.post("/token", data={"username": "a\x00b", "password": "x"})

    assert response.status_code == 401


def test_read_current_user(client, auth_headers):
    """A logged-in user can read their own details."""
    response = client.get("/users/me", headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["email"] == "user@example.com"
