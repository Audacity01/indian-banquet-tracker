from pydantic import BaseModel


class DashboardStats(BaseModel):
    total_events: int
    total_vendors: int
    total_bids: int
    total_budget: float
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


class EventBudget(BaseModel):
    """An event's budget next to the costs recorded against it."""

    event_id: int
    event_name: str
    budget: float
    estimated_cost: float
    actual_cost: float
    remaining: float
    utilization: float
