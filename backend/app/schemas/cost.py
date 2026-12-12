from datetime import datetime
from decimal import Decimal
from typing import ClassVar, Self

from pydantic import Field, model_validator

from app.models.enums import Category
from app.schemas.common import Money, NonNegativeMoney, PartialUpdate, Payload, Response


class CostCreate(Payload):
    event_id: int = Field(gt=0)
    vendor_id: int | None = Field(default=None, gt=0)
    category: Category
    description: str | None = Field(default=None, max_length=500)
    estimated_amount: NonNegativeMoney = Decimal(0)
    actual_amount: NonNegativeMoney = Decimal(0)
    is_paid: bool = False
    payment_date: datetime | None = None

    @model_validator(mode="after")
    def _has_an_amount(self) -> Self:
        if not self.estimated_amount and not self.actual_amount:
            raise ValueError("Enter an estimated or an actual amount")
        return self


class CostUpdate(PartialUpdate):
    required_fields: ClassVar[frozenset[str]] = frozenset(
        {"category", "estimated_amount", "actual_amount", "is_paid"}
    )

    vendor_id: int | None = Field(default=None, gt=0)
    category: Category | None = None
    description: str | None = Field(default=None, max_length=500)
    estimated_amount: NonNegativeMoney | None = None
    actual_amount: NonNegativeMoney | None = None
    is_paid: bool | None = None
    payment_date: datetime | None = None


class CostResponse(Response):
    id: int
    event_id: int
    vendor_id: int | None
    bid_id: int | None
    category: Category
    description: str | None
    estimated_amount: Money
    actual_amount: Money
    is_paid: bool
    payment_date: datetime | None
    created_at: datetime | None
    updated_at: datetime | None
    vendor_name: str | None = None
    event_name: str | None = None
