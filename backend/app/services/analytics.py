"""Read-only aggregates for the dashboard and the price-analysis page."""

from decimal import ROUND_HALF_UP, Decimal
from typing import Any

from sqlalchemy import case, func, select
from sqlalchemy.orm import Session, selectinload

from app.models import Bid, Cost, Event, Vendor
from app.models.enums import BidStatus, Category
from app.schemas.analytics import DashboardStats, EventBudget, PriceAnalysis, VendorPriceComparison

CENT = Decimal("0.01")


def _money(value: object) -> Decimal:
    """Aggregates come back as Decimal, float or int depending on the database; normalise them."""
    if value is None:
        return Decimal("0.00")
    return Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP)


def _percent(part: Decimal | int, whole: Decimal | int) -> float:
    if not whole:
        return 0.0
    return float((Decimal(part) / Decimal(whole) * 100).quantize(CENT, rounding=ROUND_HALF_UP))


def dashboard(db: Session) -> DashboardStats:
    total_budget = _money(db.scalar(select(func.sum(Event.budget))))
    total_actual = _money(db.scalar(select(func.sum(Cost.actual_amount))))
    return DashboardStats(
        total_events=db.scalar(select(func.count(Event.id))) or 0,
        total_vendors=db.scalar(select(func.count(Vendor.id))) or 0,
        total_bids=db.scalar(select(func.count(Bid.id))) or 0,
        total_budget=total_budget,
        total_estimated_cost=_money(db.scalar(select(func.sum(Cost.estimated_amount)))),
        total_actual_cost=total_actual,
        budget_utilization=_percent(total_actual, total_budget),
        pending_bids=db.scalar(select(func.count(Bid.id)).where(Bid.status == BidStatus.PENDING))
        or 0,
        accepted_bids=db.scalar(select(func.count(Bid.id)).where(Bid.status == BidStatus.ACCEPTED))
        or 0,
    )


def budget_overview(db: Session, event_id: int | None = None) -> list[EventBudget]:
    """Budget against estimated and actual cost, per event. The budget is never a cost row."""
    totals = (
        select(
            Cost.event_id,
            func.sum(Cost.estimated_amount).label("estimated"),
            func.sum(Cost.actual_amount).label("actual"),
        )
        .group_by(Cost.event_id)
        .subquery()
    )
    query = (
        select(Event.id, Event.name, Event.budget, totals.c.estimated, totals.c.actual)
        .outerjoin(totals, totals.c.event_id == Event.id)
        .order_by(Event.event_date)
    )
    if event_id:
        query = query.where(Event.id == event_id)
    rows = []
    for r in db.execute(query):
        budget, actual = _money(r.budget), _money(r.actual)
        rows.append(
            EventBudget(
                event_id=r.id,
                event_name=r.name,
                budget=budget,
                estimated_cost=_money(r.estimated),
                actual_cost=actual,
                remaining=budget - actual,
                utilization=_percent(actual, budget),
            )
        )
    return rows


def price_analysis(db: Session) -> list[PriceAnalysis]:
    rows = db.execute(
        select(
            Vendor.category,
            func.avg(Bid.bid_amount).label("avg_bid"),
            func.min(Bid.bid_amount).label("min_bid"),
            func.max(Bid.bid_amount).label("max_bid"),
            func.count(Bid.id).label("total_bids"),
        )
        .join(Vendor, Bid.vendor_id == Vendor.id)
        .group_by(Vendor.category)
        .order_by(Vendor.category)
    ).all()
    return [
        PriceAnalysis(
            category=r.category,
            avg_bid_amount=_money(r.avg_bid),
            min_bid_amount=_money(r.min_bid),
            max_bid_amount=_money(r.max_bid),
            total_bids=r.total_bids,
        )
        for r in rows
    ]


def vendor_comparison(db: Session, category: Category | None = None) -> list[VendorPriceComparison]:
    """One aggregate query: average bid, bid count and acceptance rate per vendor."""
    accepted = func.sum(case((Bid.status == BidStatus.ACCEPTED, 1), else_=0))
    query = select(
        Vendor.id,
        Vendor.name,
        Vendor.category,
        func.avg(Bid.bid_amount).label("avg_bid"),
        func.count(Bid.id).label("total_bids"),
        accepted.label("accepted"),
    ).join(Bid, Bid.vendor_id == Vendor.id)
    if category:
        query = query.where(Vendor.category == category)
    query = query.group_by(Vendor.id, Vendor.name, Vendor.category).order_by(Vendor.name)
    return [
        VendorPriceComparison(
            vendor_id=r.id,
            vendor_name=r.name,
            category=r.category,
            avg_bid=_money(r.avg_bid),
            total_bids=r.total_bids,
            acceptance_rate=_percent(r.accepted or 0, r.total_bids),
        )
        for r in db.execute(query)
    ]


def recent_activity(db: Session) -> dict[str, list[dict[str, Any]]]:
    recent_events = db.scalars(
        select(Event).order_by(Event.created_at.desc(), Event.id.desc()).limit(5)
    ).all()
    recent_bids = db.scalars(
        select(Bid)
        .options(selectinload(Bid.vendor), selectinload(Bid.event))
        .order_by(Bid.submitted_at.desc(), Bid.id.desc())
        .limit(5)
    ).all()
    upcoming = db.scalars(
        select(Event).where(Event.event_date >= func.now()).order_by(Event.event_date).limit(5)
    ).all()
    return {
        "recent_events": [
            {
                "id": e.id,
                "name": e.name,
                "event_type": e.event_type,
                "status": e.status,
                "event_date": e.event_date.isoformat() if e.event_date else None,
                "budget": float(e.budget),
                "guest_count": e.guest_count,
            }
            for e in recent_events
        ],
        "recent_bids": [
            {
                "id": b.id,
                "bid_amount": float(b.bid_amount),
                "status": b.status,
                "vendor_name": b.vendor_name,
                "event_name": b.event_name,
                "submitted_at": b.submitted_at.isoformat() if b.submitted_at else None,
            }
            for b in recent_bids
        ],
        "upcoming_events": [
            {
                "id": e.id,
                "name": e.name,
                "event_type": e.event_type,
                "event_date": e.event_date.isoformat() if e.event_date else None,
                "venue": e.venue,
                "city": e.city,
                "guest_count": e.guest_count,
            }
            for e in upcoming
        ],
    }


def cost_breakdown(db: Session, event_id: int | None = None) -> list[dict[str, Any]]:
    query = select(
        Cost.category,
        func.sum(Cost.estimated_amount).label("total_estimated"),
        func.sum(Cost.actual_amount).label("total_actual"),
        func.count(Cost.id).label("count"),
    )
    if event_id:
        query = query.where(Cost.event_id == event_id)
    rows = db.execute(query.group_by(Cost.category).order_by(Cost.category)).all()
    result = []
    for r in rows:
        estimated, actual = _money(r.total_estimated), _money(r.total_actual)
        result.append(
            {
                "category": Category(r.category),
                "total_estimated": float(estimated),
                "total_actual": float(actual),
                "count": r.count,
                "variance": float(actual - estimated),
            }
        )
    return result
