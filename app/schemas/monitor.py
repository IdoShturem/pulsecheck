from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, UrlConstraints

MonitorUrl = Annotated[HttpUrl, UrlConstraints(max_length=2048)]


class MonitorCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    url: MonitorUrl


class MonitorUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    url: MonitorUrl | None = None


class MonitorRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    url: str
    created_at: datetime
