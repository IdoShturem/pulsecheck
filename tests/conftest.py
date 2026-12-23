import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, text

from app.config import DATABASE_URL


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
