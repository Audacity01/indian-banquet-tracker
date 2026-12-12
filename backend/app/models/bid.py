from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Numeric, UnicodeText, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import BidStatus, enum_column

if TYPE_CHECKING:
    from app.models.cost import Cost
    from app.models.event import Event
    from app.models.vendor import Vendor


class Bid(Base):
    __tablename__ = "bids"
    __table_args__ = (CheckConstraint("bid_amount > 0", name="bid_amount_positive"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id"), index=True)
    vendor_id: Mapped[int] = mapped_column(ForeignKey("vendors.id"), index=True)
    bid_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    description: Mapped[str | None] = mapped_column(UnicodeText)
    status: Mapped[BidStatus] = mapped_column(
        enum_column(BidStatus, "bid_status"), default=BidStatus.PENDING
    )
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime, server_default=func.now())
    notes: Mapped[str | None] = mapped_column(UnicodeText)

    event: Mapped[Event] = relationship(back_populates="bids")
    vendor: Mapped[Vendor] = relationship(back_populates="bids")
    cost: Mapped[Cost | None] = relationship(back_populates="bid", cascade="all, delete-orphan")

    @property
    def event_name(self) -> str | None:
        return self.event.name if self.event else None

    @property
    def vendor_name(self) -> str | None:
        return self.vendor.name if self.vendor else None
