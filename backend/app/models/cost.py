from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, Numeric, Unicode, func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import Category, enum_column

if TYPE_CHECKING:
    from app.models.bid import Bid
    from app.models.event import Event
    from app.models.vendor import Vendor


class Cost(Base):
    __tablename__ = "costs"
    __table_args__ = (
        CheckConstraint(
            "estimated_amount >= 0 AND actual_amount >= 0", name="amounts_non_negative"
        ),
        # At most one cost per bid. A filtered index, because a SQL Server UNIQUE constraint
        # would also allow only one NULL, i.e. only one manual cost.
        Index(
            "uq_costs_bid_id",
            "bid_id",
            unique=True,
            mssql_where=text("bid_id IS NOT NULL"),
            sqlite_where=text("bid_id IS NOT NULL"),
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id"), index=True)
    vendor_id: Mapped[int | None] = mapped_column(ForeignKey("vendors.id"), index=True)
    # Set only for the cost an accepted bid creates; the bid owns it (see app/services/bids.py).
    bid_id: Mapped[int | None] = mapped_column(ForeignKey("bids.id"))
    category: Mapped[Category] = mapped_column(enum_column(Category, "category"))
    description: Mapped[str | None] = mapped_column(Unicode(500))
    estimated_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal(0))
    actual_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal(0))
    is_paid: Mapped[bool] = mapped_column(default=False)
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
