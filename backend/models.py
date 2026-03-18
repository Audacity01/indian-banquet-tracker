from sqlalchemy import (
    Column, Integer, String, Float, DateTime, ForeignKey, Text, Enum as SQLEnum
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base
import enum


class EventStatus(str, enum.Enum):
    PLANNING = "Planning"
    CONFIRMED = "Confirmed"
    IN_PROGRESS = "In Progress"
    COMPLETED = "Completed"
    CANCELLED = "Cancelled"


class BidStatus(str, enum.Enum):
    PENDING = "Pending"
    ACCEPTED = "Accepted"
    REJECTED = "Rejected"
    NEGOTIATING = "Negotiating"


class VendorCategory(str, enum.Enum):
    CATERING = "Catering"
    DECORATION = "Decoration"
    VENUE = "Venue"
    ENTERTAINMENT = "Entertainment"
    PHOTOGRAPHY = "Photography"
    TRANSPORTATION = "Transportation"
    FLORIST = "Florist"
    LIGHTING = "Lighting"
    OTHER = "Other"


class Vendor(Base):
    __tablename__ = "vendors"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(200), nullable=False)
    category = Column(String(50), nullable=False)
    contact_person = Column(String(200))
    phone = Column(String(20))
    email = Column(String(200))
    address = Column(Text)
    city = Column(String(100))
    rating = Column(Float, default=0.0)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    bids = relationship("Bid", back_populates="vendor", cascade="all, delete-orphan")
    costs = relationship("Cost", back_populates="vendor", cascade="all, delete-orphan")


class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(300), nullable=False)
    event_type = Column(String(100), nullable=False)
    description = Column(Text)
    event_date = Column(DateTime, nullable=False)
    venue = Column(String(300))
    city = Column(String(100))
    guest_count = Column(Integer, default=0)
    budget = Column(Float, default=0.0)
    status = Column(String(50), default=EventStatus.PLANNING.value)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    bids = relationship("Bid", back_populates="event", cascade="all, delete-orphan")
    costs = relationship("Cost", back_populates="event", cascade="all, delete-orphan")


class Bid(Base):
    __tablename__ = "bids"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
    vendor_id = Column(Integer, ForeignKey("vendors.id"), nullable=False)
    bid_amount = Column(Float, nullable=False)
    description = Column(Text)
    status = Column(String(50), default=BidStatus.PENDING.value)
    submitted_at = Column(DateTime, server_default=func.now())
    notes = Column(Text)

    event = relationship("Event", back_populates="bids")
    vendor = relationship("Vendor", back_populates="bids")


class Cost(Base):
    __tablename__ = "costs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
    vendor_id = Column(Integer, ForeignKey("vendors.id"), nullable=True)
    category = Column(String(100), nullable=False)
    description = Column(String(500))
    estimated_amount = Column(Float, default=0.0)
    actual_amount = Column(Float, default=0.0)
    is_paid = Column(Integer, default=0)
    payment_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    event = relationship("Event", back_populates="costs")
    vendor = relationship("Vendor", back_populates="costs")
