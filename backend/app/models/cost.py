from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Float, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.bid import Bid
    from app.models.event import Event
    from app.models.vendor import Vendor


class Cost(Base):
    __tablename__ = "costs"

    id: Mapped[int] = mapped_column(primary_key=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id"), index=True)
    vendor_id: Mapped[int | None] = mapped_column(ForeignKey("vendors.id"), index=True)
    # Set only for the cost an accepted bid creates; the bid owns it (see app/services/bids.py).
    bid_id: Mapped[int | None] = mapped_column(ForeignKey("bids.id"), unique=True)
    category: Mapped[str] = mapped_column(String(100))
    description: Mapped[str | None] = mapped_column(String(500))
    estimated_amount: Mapped[float] = mapped_column(Float, default=0.0)
    actual_amount: Mapped[float] = mapped_column(Float, default=0.0)
    is_paid: Mapped[int] = mapped_column(default=0)
    payment_date: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime | None] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    event: Mapped[Event] = relationship(back_populates="costs")
    vendor: Mapped[Vendor | None] = relationship(back_populates="costs")
    bid: Mapped[Bid | None] = relationship(back_populates="cost")

    @property
    def event_name(self) -> str | None:
        return self.event.name if self.event else None

    @property
    def vendor_name(self) -> str | None:
        return self.vendor.name if self.vendor else None
