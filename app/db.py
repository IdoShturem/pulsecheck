from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session

from app.config import DATABASE_URL


class Base(DeclarativeBase):
    """Parent of all models; keeps the shared list of tables."""


engine = create_engine(DATABASE_URL)


def get_session() -> Iterator[Session]:
    """Give each request its own session and close it afterwards."""
    with Session(engine) as session:
        yield session
