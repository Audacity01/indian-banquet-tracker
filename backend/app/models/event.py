from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, Numeric, Unicode, UnicodeText, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import EventStatus, EventType, enum_column

if TYPE_CHECKING:
    from app.models.bid import Bid
    from app.models.cost import Cost


class Event(Base):
    __tablename__ = "events"
    __table_args__ = (
        CheckConstraint("budget >= 0", name="budget_non_negative"),
        CheckConstraint("guest_count >= 0", name="guest_count_non_negative"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(Unicode(200))
    event_type: Mapped[EventType] = mapped_column(enum_column(EventType, "event_type"))
    description: Mapped[str | None] = mapped_column(UnicodeText)
    event_date: Mapped[datetime] = mapped_column(DateTime, index=True)
    venue: Mapped[str | None] = mapped_column(Unicode(200))
    city: Mapped[str | None] = mapped_column(Unicode(100))
    guest_count: Mapped[int] = mapped_column(default=0)
    # The budget is only ever stored here; analytics compares it with the event's costs.
    budget: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal(0))
    status: Mapped[EventStatus] = mapped_column(
        enum_column(EventStatus, "event_status"), default=EventStatus.PLANNING
    )
    created_at: Mapped[datetime | None] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    bids: Mapped[list[Bid]] = relationship(back_populates="event", cascade="all, delete-orphan")
    costs: Mapped[list[Cost]] = relationship(back_populates="event", cascade="all, delete-orphan")
