import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from app.config import DATABASE_URL
from app.db import engine, get_session
from app.main import app


@pytest.fixture(scope="session", autouse=True)
def prepare_test_database():
    """Create the test database if missing and apply all migrations."""
    db_name = DATABASE_URL.database
    if not db_name.endswith("_test"):
        pytest.exit(f"Refusing to run tests on database '{db_name}'", returncode=1)

    # CREATE DATABASE can't run inside a transaction, hence AUTOCOMMIT.
    admin_engine = create_engine(
        DATABASE_URL.set(database="postgres"), isolation_level="AUTOCOMMIT"
    )
    with admin_engine.connect() as connection:
        exists = connection.scalar(
            text("SELECT 1 FROM pg_database WHERE datname = :name"),
            {"name": db_name},
        )
        if not exists:
            connection.execute(text(f'CREATE DATABASE "{db_name}"'))
    admin_engine.dispose()

    command.upgrade(Config("alembic.ini"), "head")


@pytest.fixture
def connection():
    """Database connection that is rolled back after the test."""
    with engine.connect() as connection:
        transaction = connection.begin()
        yield connection
        transaction.rollback()


@pytest.fixture
def client(connection):
    """API client whose requests use the test connection."""

    def get_test_session():
        """Replace get_session during tests."""
        # With savepoints, commit() in the app doesn't end the outer transaction.
        with Session(connection, join_transaction_mode="create_savepoint") as session:
            yield session

    app.dependency_overrides[get_session] = get_test_session
    yield TestClient(app)
    app.dependency_overrides.clear()


def log_in_new_user(client, email):
    """Sign up a user and return their Authorization header."""
    password = "test-password"
    client.post("/users", json={"email": email, "password": password})
    response = client.post("/token", data={"username": email, "password": password})
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


@pytest.fixture
def auth_headers(client):
    """Authorization header of a logged-in user."""
    return log_in_new_user(client, "user@example.com")


@pytest.fixture
def other_auth_headers(client):
    """Authorization header of a second logged-in user."""
    return log_in_new_user(client, "other@example.com")
