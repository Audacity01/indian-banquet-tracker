from datetime import datetime

from pydantic import BaseModel, ConfigDict


class CostCreate(BaseModel):
    event_id: int
    vendor_id: int | None = None
    category: str
    description: str | None = None
    estimated_amount: float = 0.0
    actual_amount: float = 0.0
    is_paid: int = 0
    payment_date: datetime | None = None


class CostUpdate(BaseModel):
    vendor_id: int | None = None
    category: str | None = None
    description: str | None = None
    estimated_amount: float | None = None
    actual_amount: float | None = None
    is_paid: int | None = None
    payment_date: datetime | None = None


class CostResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_id: int
    vendor_id: int | None
    bid_id: int | None
    category: str
    description: str | None
    estimated_amount: float
    actual_amount: float
    is_paid: int
    payment_date: datetime | None
    created_at: datetime | None
    updated_at: datetime | None
    vendor_name: str | None = None
    event_name: str | None = None
