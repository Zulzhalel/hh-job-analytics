"""Схемы города."""

from pydantic import BaseModel, ConfigDict


class CityRead(BaseModel):
    """Город в ответах API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    hh_id: int
    name: str
