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


def test_read_current_user(client, auth_headers):
    """A logged-in user can read their own details."""
    response = client.get("/users/me", headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["email"] == "user@example.com"


def test_read_current_user_without_token(client):
    """A request without a token is rejected."""
    response = client.get("/users/me")

    assert response.status_code == 401
