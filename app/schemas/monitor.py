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
    name: MonitorName
    url: MonitorUrl


class MonitorUpdate(BaseModel):
    name: MonitorName | None = None
    url: MonitorUrl | None = None


class MonitorRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    url: str
    created_at: datetime
