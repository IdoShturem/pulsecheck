from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, UrlConstraints

# Postgres text can't contain NUL characters.
MonitorName = Annotated[
    str, Field(min_length=1, max_length=255, pattern=r"^[^\x00]*$")
]
MonitorUrl = Annotated[HttpUrl, UrlConstraints(max_length=2048)]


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
