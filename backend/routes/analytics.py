from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from database import get_db
from models import Event, Vendor, Bid, Cost
from schemas import DashboardStats, PriceAnalysis, VendorPriceComparison

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.get("/dashboard", response_model=DashboardStats)
def get_dashboard(db: Session = Depends(get_db)):
    total_events = db.query(func.count(Event.id)).scalar() or 0
    total_vendors = db.query(func.count(Vendor.id)).scalar() or 0
    total_bids = db.query(func.count(Bid.id)).scalar() or 0
    total_estimated = db.query(func.coalesce(func.sum(Cost.estimated_amount), 0)).scalar()
    total_actual = db.query(func.coalesce(func.sum(Cost.actual_amount), 0)).scalar()
    total_budget = db.query(func.coalesce(func.sum(Event.budget), 0)).scalar()
    budget_util = (total_actual / total_budget * 100) if total_budget > 0 else 0
    pending = db.query(func.count(Bid.id)).filter(Bid.status == "Pending").scalar() or 0
    accepted = db.query(func.count(Bid.id)).filter(Bid.status == "Accepted").scalar() or 0

    return DashboardStats(
        total_events=total_events,
        total_vendors=total_vendors,
        total_bids=total_bids,
        total_estimated_cost=round(total_estimated, 2),
        total_actual_cost=round(total_actual, 2),
        budget_utilization=round(budget_util, 2),
        pending_bids=pending,
        accepted_bids=accepted,
    )


@router.get("/price-analysis", response_model=List[PriceAnalysis])
def get_price_analysis(db: Session = Depends(get_db)):
    results = (
        db.query(
            Vendor.category,
            func.avg(Bid.bid_amount).label("avg_bid"),
            func.min(Bid.bid_amount).label("min_bid"),
            func.max(Bid.bid_amount).label("max_bid"),
            func.count(Bid.id).label("total_bids"),
        )
        .join(Vendor, Bid.vendor_id == Vendor.id)
        .group_by(Vendor.category)
        .all()
    )
    return [
        PriceAnalysis(
            category=r.category,
            avg_bid_amount=round(r.avg_bid, 2),
            min_bid_amount=round(r.min_bid, 2),
            max_bid_amount=round(r.max_bid, 2),
            total_bids=r.total_bids,
        )
        for r in results
    ]


@router.get("/vendor-comparison", response_model=List[VendorPriceComparison])
def get_vendor_comparison(category: str = None, db: Session = Depends(get_db)):
    query = (
        db.query(
            Vendor.id,
            Vendor.name,
            Vendor.category,
            func.avg(Bid.bid_amount).label("avg_bid"),
            func.count(Bid.id).label("total_bids"),
        )
        .join(Bid, Bid.vendor_id == Vendor.id)
    )
    if category:
        query = query.filter(Vendor.category == category)
    results = query.group_by(Vendor.id, Vendor.name, Vendor.category).all()

    comparisons = []
    for r in results:
        accepted = (
            db.query(func.count(Bid.id))
            .filter(Bid.vendor_id == r.id, Bid.status == "Accepted")
            .scalar() or 0
        )
        rate = (accepted / r.total_bids * 100) if r.total_bids > 0 else 0
        comparisons.append(
            VendorPriceComparison(
                vendor_id=r.id,
                vendor_name=r.name,
                category=r.category,
                avg_bid=round(r.avg_bid, 2),
                total_bids=r.total_bids,
                acceptance_rate=round(rate, 2),
            )
        )
    return comparisons


@router.get("/recent-activity")
def get_recent_activity(db: Session = Depends(get_db)):
    recent_events = (
        db.query(Event)
        .order_by(Event.created_at.desc())
        .limit(5)
        .all()
    )
    recent_bids = (
        db.query(Bid)
        .order_by(Bid.submitted_at.desc())
        .limit(5)
        .all()
    )
    upcoming_events = (
        db.query(Event)
        .filter(Event.event_date >= func.now())
        .order_by(Event.event_date.asc())
        .limit(5)
        .all()
    )
    return {
        "recent_events": [
            {"id": e.id, "name": e.name, "event_type": e.event_type, "status": e.status,
             "event_date": e.event_date.isoformat() if e.event_date else None,
             "budget": e.budget, "guest_count": e.guest_count}
            for e in recent_events
        ],
        "recent_bids": [
            {"id": b.id, "bid_amount": b.bid_amount, "status": b.status,
             "vendor_name": b.vendor.name if b.vendor else None,
             "event_name": b.event.name if b.event else None,
             "submitted_at": b.submitted_at.isoformat() if b.submitted_at else None}
            for b in recent_bids
        ],
        "upcoming_events": [
            {"id": e.id, "name": e.name, "event_type": e.event_type,
             "event_date": e.event_date.isoformat() if e.event_date else None,
             "venue": e.venue, "city": e.city, "guest_count": e.guest_count}
            for e in upcoming_events
        ],
    }


@router.get("/cost-breakdown")
def get_cost_breakdown(event_id: int = None, db: Session = Depends(get_db)):
    query = db.query(
        Cost.category,
        func.sum(Cost.estimated_amount).label("total_estimated"),
        func.sum(Cost.actual_amount).label("total_actual"),
        func.count(Cost.id).label("count"),
    )
    if event_id:
        query = query.filter(Cost.event_id == event_id)
    results = query.group_by(Cost.category).all()
    return [
        {
            "category": r.category,
            "total_estimated": round(r.total_estimated, 2),
            "total_actual": round(r.total_actual, 2),
            "count": r.count,
            "variance": round(r.total_actual - r.total_estimated, 2),
        }
        for r in results
    ]
