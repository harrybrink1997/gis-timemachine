from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class LocationCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    lon: float = Field(ge=-180, le=180)
    lat: float = Field(ge=-90, le=90)


class LocationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    lon: float
    lat: float
    timezone: str
    created_at: datetime


class FlightCreate(BaseModel):
    location_id: UUID
    flight_date_time: datetime


class FlightRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    location_id: UUID
    location_name: str
    timezone: str
    flight_date_time_local: str
    created_at: datetime
