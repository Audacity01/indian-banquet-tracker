from datetime import datetime
from decimal import Decimal
from typing import ClassVar

from pydantic import Field

from app.models.enums import EventStatus, EventType
from app.schemas.common import (
    City,
    LongText,
    Money,
    Name,
    NonNegativeMoney,
    PartialUpdate,
    Payload,
    Response,
    ShortText,
)


class EventCreate(Payload):
    name: Name
    event_type: EventType
    description: LongText | None = None
    event_date: datetime
    venue: ShortText | None = None
    city: City | None = None
    guest_count: int = Field(default=0, ge=0, le=100_000)
    budget: NonNegativeMoney = Decimal(0)
    status: EventStatus = EventStatus.PLANNING


class EventUpdate(PartialUpdate):
    required_fields: ClassVar[frozenset[str]] = frozenset(
        {"name", "event_type", "event_date", "guest_count", "budget", "status"}
    )

    name: Name | None = None
    event_type: EventType | None = None
    description: LongText | None = None
    event_date: datetime | None = None
    venue: ShortText | None = None
    city: City | None = None
    guest_count: int | None = Field(default=None, ge=0, le=100_000)
    budget: NonNegativeMoney | None = None
    status: EventStatus | None = None


class EventResponse(Response):
    id: int
    name: str
    event_type: EventType
    description: str | None
    event_date: datetime
    venue: str | None
    city: str | None
    guest_count: int
    budget: Money
    status: EventStatus
    created_at: datetime | None
    updated_at: datetime | None
