from pydantic import BaseModel
from typing import Optional
from datetime import datetime


# ---------- Vendor ----------
class VendorCreate(BaseModel):
    name: str
    category: str
    contact_person: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    rating: Optional[float] = 0.0


class VendorUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    contact_person: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    rating: Optional[float] = None


class VendorResponse(BaseModel):
    id: int
    name: str
    category: str
    contact_person: Optional[str]
    phone: Optional[str]
    email: Optional[str]
    address: Optional[str]
    city: Optional[str]
    rating: float
    created_at: Optional[datetime]
    updated_at: Optional[datetime]

    model_config = {"from_attributes": True}


# ---------- Event ----------
class EventCreate(BaseModel):
    name: str
    event_type: str
    description: Optional[str] = None
    event_date: datetime
    venue: Optional[str] = None
    city: Optional[str] = None
    guest_count: Optional[int] = 0
    budget: Optional[float] = 0.0
    status: Optional[str] = "Planning"


class EventUpdate(BaseModel):
    name: Optional[str] = None
    event_type: Optional[str] = None
    description: Optional[str] = None
    event_date: Optional[datetime] = None
    venue: Optional[str] = None
    city: Optional[str] = None
    guest_count: Optional[int] = None
    budget: Optional[float] = None
    status: Optional[str] = None


class EventResponse(BaseModel):
    id: int
    name: str
    event_type: str
    description: Optional[str]
    event_date: datetime
    venue: Optional[str]
    city: Optional[str]
    guest_count: int
    budget: float
    status: str
    created_at: Optional[datetime]
    updated_at: Optional[datetime]

    model_config = {"from_attributes": True}


# ---------- Bid ----------
class BidCreate(BaseModel):
    event_id: int
    vendor_id: int
    bid_amount: float
    description: Optional[str] = None
    status: Optional[str] = "Pending"
    notes: Optional[str] = None


class BidUpdate(BaseModel):
    bid_amount: Optional[float] = None
    description: Optional[str] = None
    status: Optional[str] = None
    notes: Optional[str] = None


class BidResponse(BaseModel):
    id: int
    event_id: int
    vendor_id: int
    bid_amount: float
    description: Optional[str]
    status: str
    submitted_at: Optional[datetime]
    notes: Optional[str]
    vendor_name: Optional[str] = None
    event_name: Optional[str] = None

    model_config = {"from_attributes": True}


# ---------- Cost ----------
class CostCreate(BaseModel):
    event_id: int
    vendor_id: Optional[int] = None
    category: str
    description: Optional[str] = None
    estimated_amount: Optional[float] = 0.0
    actual_amount: Optional[float] = 0.0
    is_paid: Optional[int] = 0
    payment_date: Optional[datetime] = None


class CostUpdate(BaseModel):
    vendor_id: Optional[int] = None
    category: Optional[str] = None
    description: Optional[str] = None
    estimated_amount: Optional[float] = None
    actual_amount: Optional[float] = None
    is_paid: Optional[int] = None
    payment_date: Optional[datetime] = None


class CostResponse(BaseModel):
    id: int
    event_id: int
    vendor_id: Optional[int]
    category: str
    description: Optional[str]
    estimated_amount: float
    actual_amount: float
    is_paid: int
    payment_date: Optional[datetime]
    created_at: Optional[datetime]
    updated_at: Optional[datetime]
    vendor_name: Optional[str] = None
    event_name: Optional[str] = None

    model_config = {"from_attributes": True}


# ---------- Dashboard / Analytics ----------
class DashboardStats(BaseModel):
    total_events: int
    total_vendors: int
    total_bids: int
    total_estimated_cost: float
    total_actual_cost: float
    budget_utilization: float
    pending_bids: int
    accepted_bids: int


class PriceAnalysis(BaseModel):
    category: str
    avg_bid_amount: float
    min_bid_amount: float
    max_bid_amount: float
    total_bids: int


class VendorPriceComparison(BaseModel):
    vendor_id: int
    vendor_name: str
    category: str
    avg_bid: float
    total_bids: int
    acceptance_rate: float
