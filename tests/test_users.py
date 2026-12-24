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
