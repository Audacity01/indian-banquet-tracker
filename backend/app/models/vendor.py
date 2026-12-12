from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, Float, String, Unicode, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import Category, enum_column

if TYPE_CHECKING:
    from app.models.bid import Bid
    from app.models.cost import Cost


class Vendor(Base):
    __tablename__ = "vendors"
    __table_args__ = (CheckConstraint("rating >= 0 AND rating <= 5", name="rating_range"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(Unicode(200))
    category: Mapped[Category] = mapped_column(enum_column(Category, "category"))
    contact_person: Mapped[str | None] = mapped_column(Unicode(200))
    phone: Mapped[str | None] = mapped_column(String(20))
    email: Mapped[str | None] = mapped_column(String(254))
    address: Mapped[str | None] = mapped_column(Unicode(500))
    city: Mapped[str | None] = mapped_column(Unicode(100))
    rating: Mapped[float] = mapped_column(Float, default=0.0)
    created_at: Mapped[datetime | None] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    bids: Mapped[list[Bid]] = relationship(back_populates="vendor", cascade="all, delete-orphan")
    costs: Mapped[list[Cost]] = relationship(back_populates="vendor", cascade="all, delete-orphan")
