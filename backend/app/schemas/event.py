from datetime import datetime

from pydantic import BaseModel, ConfigDict


class EventCreate(BaseModel):
    name: str
    event_type: str
    description: str | None = None
    event_date: datetime
    venue: str | None = None
    city: str | None = None
    guest_count: int = 0
    budget: float = 0.0
    status: str = "Planning"


class EventUpdate(BaseModel):
    name: str | None = None
    event_type: str | None = None
    description: str | None = None
    event_date: datetime | None = None
    venue: str | None = None
    city: str | None = None
    guest_count: int | None = None
    budget: float | None = None
    status: str | None = None


class EventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    event_type: str
    description: str | None
    event_date: datetime
    venue: str | None
    city: str | None
    guest_count: int
    budget: float
    status: str
    created_at: datetime | None
    updated_at: datetime | None
