from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Bid, Cost, Event, Vendor
from app.schemas.analytics import DashboardStats, EventBudget, PriceAnalysis, VendorPriceComparison


def dashboard(db: Session) -> DashboardStats:
    total_actual = db.scalar(select(func.coalesce(func.sum(Cost.actual_amount), 0))) or 0
    total_budget = db.scalar(select(func.coalesce(func.sum(Event.budget), 0))) or 0
    return DashboardStats(
        total_events=db.scalar(select(func.count(Event.id))) or 0,
        total_vendors=db.scalar(select(func.count(Vendor.id))) or 0,
        total_bids=db.scalar(select(func.count(Bid.id))) or 0,
        total_budget=round(total_budget, 2),
        total_estimated_cost=round(
            db.scalar(select(func.coalesce(func.sum(Cost.estimated_amount), 0))) or 0, 2
        ),
        total_actual_cost=round(total_actual, 2),
        budget_utilization=round(total_actual / total_budget * 100, 2) if total_budget else 0,
        pending_bids=db.scalar(select(func.count(Bid.id)).where(Bid.status == "Pending")) or 0,
        accepted_bids=db.scalar(select(func.count(Bid.id)).where(Bid.status == "Accepted")) or 0,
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
        select(
            Event.id,
            Event.name,
            Event.budget,
            func.coalesce(totals.c.estimated, 0).label("estimated"),
            func.coalesce(totals.c.actual, 0).label("actual"),
        )
        .outerjoin(totals, totals.c.event_id == Event.id)
        .order_by(Event.event_date)
    )
    if event_id:
        query = query.where(Event.id == event_id)
    return [
        EventBudget(
            event_id=r.id,
            event_name=r.name,
            budget=round(r.budget, 2),
            estimated_cost=round(r.estimated, 2),
            actual_cost=round(r.actual, 2),
            remaining=round(r.budget - r.actual, 2),
            utilization=round(r.actual / r.budget * 100, 2) if r.budget else 0,
        )
        for r in db.execute(query)
    ]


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
    ).all()
    return [
        PriceAnalysis(
            category=r.category,
            avg_bid_amount=round(r.avg_bid, 2),
            min_bid_amount=round(r.min_bid, 2),
            max_bid_amount=round(r.max_bid, 2),
            total_bids=r.total_bids,
        )
        for r in rows
    ]


def vendor_comparison(db: Session, category: str | None = None) -> list[VendorPriceComparison]:
    query = select(
        Vendor.id,
        Vendor.name,
        Vendor.category,
        func.avg(Bid.bid_amount).label("avg_bid"),
        func.count(Bid.id).label("total_bids"),
    ).join(Bid, Bid.vendor_id == Vendor.id)
    if category:
        query = query.where(Vendor.category == category)
    rows = db.execute(query.group_by(Vendor.id, Vendor.name, Vendor.category)).all()
    result = []
    for r in rows:
        accepted = (
            db.scalar(
                select(func.count(Bid.id)).where(Bid.vendor_id == r.id, Bid.status == "Accepted")
            )
            or 0
        )
        result.append(
            VendorPriceComparison(
                vendor_id=r.id,
                vendor_name=r.name,
                category=r.category,
                avg_bid=round(r.avg_bid, 2),
                total_bids=r.total_bids,
                acceptance_rate=round(accepted / r.total_bids * 100, 2) if r.total_bids else 0,
            )
        )
    return result


def recent_activity(db: Session) -> dict[str, list[dict[str, Any]]]:
    recent_events = db.scalars(select(Event).order_by(Event.created_at.desc()).limit(5)).all()
    recent_bids = db.scalars(select(Bid).order_by(Bid.submitted_at.desc()).limit(5)).all()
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
                "budget": e.budget,
                "guest_count": e.guest_count,
            }
            for e in recent_events
        ],
        "recent_bids": [
            {
                "id": b.id,
                "bid_amount": b.bid_amount,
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
    rows = db.execute(query.group_by(Cost.category)).all()
    return [
        {
            "category": r.category,
            "total_estimated": round(r.total_estimated, 2),
            "total_actual": round(r.total_actual, 2),
            "count": r.count,
            "variance": round(r.total_actual - r.total_estimated, 2),
        }
        for r in rows
    ]
