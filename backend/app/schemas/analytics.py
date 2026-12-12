from pydantic import BaseModel

from app.models.enums import Category
from app.schemas.common import Money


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
