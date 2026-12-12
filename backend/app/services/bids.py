from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Bid, Cost, Event, Vendor
from app.schemas.bid import BidCreate, BidUpdate
from app.services.errors import NotFoundError


def _link_vendor_to_cost(db: Session, bid: Bid) -> None:
    """An accepted bid becomes a cost for the event, at the bid amount."""
    vendor = db.get(Vendor, bid.vendor_id)
    if vendor is None:
        return
    existing = db.scalars(
        select(Cost).where(Cost.event_id == bid.event_id, Cost.vendor_id == bid.vendor_id)
    ).first()
    if existing:
        existing.actual_amount = bid.bid_amount
        existing.description = f"Bid accepted from {vendor.name}"
    else:
        db.add(
            Cost(
                event_id=bid.event_id,
                vendor_id=bid.vendor_id,
                category=vendor.category,
                description=f"Bid accepted from {vendor.name}",
                estimated_amount=bid.bid_amount,
                actual_amount=bid.bid_amount,
                is_paid=0,
            )
        )
    db.commit()


def list_bids(
    db: Session,
    event_id: int | None = None,
    vendor_id: int | None = None,
    status: str | None = None,
) -> list[Bid]:
    query = select(Bid)
    if event_id:
        query = query.where(Bid.event_id == event_id)
    if vendor_id:
        query = query.where(Bid.vendor_id == vendor_id)
    if status:
        query = query.where(Bid.status == status)
    return list(db.scalars(query.order_by(Bid.submitted_at.desc())))


def get_bid(db: Session, bid_id: int) -> Bid:
    bid = db.get(Bid, bid_id)
    if bid is None:
        raise NotFoundError("Bid not found")
    return bid


def create_bid(db: Session, data: BidCreate) -> Bid:
    if db.get(Event, data.event_id) is None:
        raise NotFoundError("Event not found")
    if db.get(Vendor, data.vendor_id) is None:
        raise NotFoundError("Vendor not found")
    bid = Bid(**data.model_dump())
    db.add(bid)
    db.commit()
    db.refresh(bid)
    if bid.status == "Accepted":
        _link_vendor_to_cost(db, bid)
    return bid


def update_bid(db: Session, bid_id: int, data: BidUpdate) -> Bid:
    bid = get_bid(db, bid_id)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(bid, key, value)
    db.commit()
    db.refresh(bid)
    if bid.status == "Accepted":
        _link_vendor_to_cost(db, bid)
    return bid


def delete_bid(db: Session, bid_id: int) -> None:
    db.delete(get_bid(db, bid_id))
    db.commit()
