from datetime import datetime

from pydantic import BaseModel, ConfigDict


class BidCreate(BaseModel):
    event_id: int
    vendor_id: int
    bid_amount: float
    description: str | None = None
    status: str = "Pending"
    notes: str | None = None


class BidUpdate(BaseModel):
    bid_amount: float | None = None
    description: str | None = None
    status: str | None = None
    notes: str | None = None


class BidResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_id: int
    vendor_id: int
    bid_amount: float
    description: str | None
    status: str
    submitted_at: datetime | None
    notes: str | None
    vendor_name: str | None = None
    event_name: str | None = None
