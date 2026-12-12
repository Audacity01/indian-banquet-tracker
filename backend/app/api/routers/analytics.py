from fastapi import APIRouter

from app.api.deps import DbSession
from app.models.enums import Category
from app.schemas.analytics import (
    CostBreakdown,
    DashboardStats,
    EventBudget,
    PriceAnalysis,
    RecentActivity,
    VendorPriceComparison,
)
from app.services import analytics as service

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.get("/dashboard", response_model=DashboardStats)
def dashboard(db: DbSession) -> DashboardStats:
    return service.dashboard(db)


@router.get("/budget", response_model=list[EventBudget])
def budget_overview(db: DbSession, event_id: int | None = None) -> list[EventBudget]:
    return service.budget_overview(db, event_id=event_id)


@router.get("/price-analysis", response_model=list[PriceAnalysis])
def price_analysis(db: DbSession) -> list[PriceAnalysis]:
    return service.price_analysis(db)


@router.get("/vendor-comparison", response_model=list[VendorPriceComparison])
def vendor_comparison(
    db: DbSession, category: Category | None = None
) -> list[VendorPriceComparison]:
    return service.vendor_comparison(db, category=category)


@router.get("/recent-activity", response_model=RecentActivity)
def recent_activity(db: DbSession) -> RecentActivity:
    return service.recent_activity(db)


@router.get("/cost-breakdown", response_model=list[CostBreakdown])
def cost_breakdown(db: DbSession, event_id: int | None = None) -> list[CostBreakdown]:
    return service.cost_breakdown(db, event_id=event_id)
