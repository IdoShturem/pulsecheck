from datetime import datetime
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, HttpUrl

# Postgres text can't contain NUL characters.
MonitorName = Annotated[
    str, Field(min_length=1, max_length=255, pattern=r"^[^\x00]*$")
]


def check_url_length(url: HttpUrl) -> HttpUrl:
    """Reject a URL whose stored, percent-encoded form is too long."""
    if len(str(url)) > 2048:
        raise ValueError("URL is too long")
    return url


MonitorUrl = Annotated[HttpUrl, AfterValidator(check_url_length)]


class MonitorCreate(BaseModel):
    """Data for a new monitor; the owner comes from the token."""

    name: MonitorName
    url: MonitorUrl


class MonitorUpdate(BaseModel):
    """Changes to a monitor; a missing or null field stays as it is."""

    name: MonitorName | None = None
    url: MonitorUrl | None = None


class MonitorRead(BaseModel):
    """Monitor details the API returns."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    url: str
    created_at: datetime
