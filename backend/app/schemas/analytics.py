from datetime import datetime

from pydantic import BaseModel

from app.models.enums import BidStatus, Category, EventStatus, EventType
from app.schemas.common import Money, Response


class DashboardStats(BaseModel):
    total_events: int
    total_vendors: int
    total_bids: int
    total_budget: Money
    total_estimated_cost: Money
    total_actual_cost: Money
    budget_utilization: float
    pending_bids: int
    accepted_bids: int


class EventBudget(BaseModel):
    """An event's budget next to the costs recorded against it."""

    event_id: int
    event_name: str
    budget: Money
    estimated_cost: Money
    actual_cost: Money
    remaining: Money
    utilization: float


class PriceAnalysis(BaseModel):
    category: Category
    avg_bid_amount: Money
    min_bid_amount: Money
    max_bid_amount: Money
    total_bids: int


class VendorPriceComparison(BaseModel):
    vendor_id: int
    vendor_name: str
    category: Category
    avg_bid: Money
    total_bids: int
    acceptance_rate: float


class CostBreakdown(BaseModel):
    category: Category
    total_estimated: Money
    total_actual: Money
    count: int
    variance: Money


class RecentEvent(Response):
    id: int
    name: str
    event_type: EventType
    status: EventStatus
    event_date: datetime
    budget: Money
    guest_count: int


class RecentBid(Response):
    id: int
    bid_amount: Money
    status: BidStatus
    vendor_name: str | None
    event_name: str | None
    submitted_at: datetime | None


class UpcomingEvent(Response):
    id: int
    name: str
    event_type: EventType
    event_date: datetime
    venue: str | None
    city: str | None
    guest_count: int


class RecentActivity(BaseModel):
    recent_events: list[RecentEvent]
    recent_bids: list[RecentBid]
    upcoming_events: list[UpcomingEvent]
