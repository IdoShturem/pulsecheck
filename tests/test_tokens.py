import jwt
from sqlalchemy import delete

from app.config import JWT_ALGORITHM, JWT_SECRET_KEY
from app.models import User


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


def test_read_current_user_with_expired_token(client, auth_headers):
    """An expired token is rejected."""
    token = auth_headers["Authorization"].removeprefix("Bearer ")
    payload = jwt.decode(token, options={"verify_signature": False})
    payload["exp"] = 0
    expired = jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)

    response = client.get("/users/me", headers={"Authorization": f"Bearer {expired}"})

    assert response.status_code == 401


def test_read_current_user_with_deleted_user(client, connection, auth_headers):
    """A valid token stops working when its user is deleted."""
    assert client.get("/users/me", headers=auth_headers).status_code == 200

    connection.execute(delete(User).where(User.email == "user@example.com"))

    assert client.get("/users/me", headers=auth_headers).status_code == 401
