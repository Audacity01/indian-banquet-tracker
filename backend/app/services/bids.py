"""Bids, and the cost an accepted bid creates.

Rules (each operation is one transaction):
- Accepting a bid creates exactly one cost for its event, at the bid amount, owned by the bid.
- Changing the amount of an accepted bid updates that cost.
- Moving a bid out of Accepted, or deleting it, removes that cost.
- A paid cost is never changed or removed through its bid: the request fails with 409.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models import Bid, Cost, Event, Vendor
from app.models.enums import BidStatus
from app.schemas.bid import BidCreate, BidUpdate
from app.services.errors import ConflictError, NotFoundError
from app.services.pagination import Page, paginate


def _cost_for(bid: Bid, vendor: Vendor) -> Cost:
    return Cost(
        event_id=bid.event_id,
        vendor_id=bid.vendor_id,
        category=vendor.category,
        description=f"Accepted bid from {vendor.name}",
        estimated_amount=bid.bid_amount,
        actual_amount=bid.bid_amount,
        is_paid=False,
    )


def _ensure_unpaid(cost: Cost, action: str) -> None:
    if cost.is_paid:
        raise ConflictError(
            f"The cost created by this bid is already paid; mark it unpaid before you {action}."
        )


def _apply_cost_rules(bid: Bid, amount_changed: bool) -> None:
    if bid.status == BidStatus.ACCEPTED:
        if bid.cost is None:
            bid.cost = _cost_for(bid, bid.vendor)
        elif amount_changed:
            _ensure_unpaid(bid.cost, "change the bid amount")
            bid.cost.estimated_amount = bid.bid_amount
            bid.cost.actual_amount = bid.bid_amount
    elif bid.cost is not None:
        _ensure_unpaid(bid.cost, "move the bid out of Accepted")
        bid.cost = None  # delete-orphan removes the row


def list_bids(
    db: Session,
    event_id: int | None = None,
    vendor_id: int | None = None,
    status: BidStatus | None = None,
    page: Page = Page(),
) -> tuple[list[Bid], int]:
    query = select(Bid).options(selectinload(Bid.vendor), selectinload(Bid.event))
    if event_id:
        query = query.where(Bid.event_id == event_id)
    if vendor_id:
        query = query.where(Bid.vendor_id == vendor_id)
    if status:
        query = query.where(Bid.status == status)
    return paginate(db, query.order_by(Bid.submitted_at.desc(), Bid.id.desc()), page)


def get_bid(db: Session, bid_id: int) -> Bid:
    bid = db.get(Bid, bid_id)
    if bid is None:
        raise NotFoundError("Bid not found")
    return bid


def create_bid(db: Session, data: BidCreate) -> Bid:
    if db.get(Event, data.event_id) is None:
        raise NotFoundError("Event not found")
    vendor = db.get(Vendor, data.vendor_id)
    if vendor is None:
        raise NotFoundError("Vendor not found")
    bid = Bid(**data.model_dump())
    bid.vendor = vendor
    _apply_cost_rules(bid, amount_changed=False)
    db.add(bid)
    db.commit()
    db.refresh(bid)
    return bid


def update_bid(db: Session, bid_id: int, data: BidUpdate) -> Bid:
    bid = get_bid(db, bid_id)
    old_amount = bid.bid_amount
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(bid, key, value)
    _apply_cost_rules(bid, amount_changed=bid.bid_amount != old_amount)
    db.commit()
    db.refresh(bid)
    return bid


def delete_bid(db: Session, bid_id: int) -> None:
    bid = get_bid(db, bid_id)
    if bid.cost is not None:
        _ensure_unpaid(bid.cost, "delete the bid")
    db.delete(bid)
    db.commit()
