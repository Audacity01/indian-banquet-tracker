from datetime import datetime
from typing import ClassVar

from pydantic import Field

from app.models.enums import BidStatus
from app.schemas.common import LongText, Money, PartialUpdate, Payload, PositiveMoney, Response


class BidCreate(Payload):
    event_id: int = Field(gt=0)
    vendor_id: int = Field(gt=0)
    bid_amount: PositiveMoney
    description: LongText | None = None
    status: BidStatus = BidStatus.PENDING
    notes: LongText | None = None


class BidUpdate(PartialUpdate):
    """The event and vendor of a bid are fixed; submit a new bid instead."""

    required_fields: ClassVar[frozenset[str]] = frozenset({"bid_amount", "status"})

    bid_amount: PositiveMoney | None = None
    description: LongText | None = None
    status: BidStatus | None = None
    notes: LongText | None = None


class BidResponse(Response):
    id: int
    event_id: int
    vendor_id: int
    bid_amount: Money
    description: str | None
    status: BidStatus
    submitted_at: datetime | None
    notes: str | None
    vendor_name: str | None = None
    event_name: str | None = None
