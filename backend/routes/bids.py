from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from models import Bid, Vendor, Event, Cost
from schemas import BidCreate, BidUpdate, BidResponse

router = APIRouter(prefix="/api/bids", tags=["Bids"])


def _link_vendor_to_cost(db: Session, bid: Bid):
    """
    When a bid is accepted, create a cost entry linking the vendor to the event
    with the bid amount as actual_amount. This is how vendors get attached to costs.
    """
    vendor = db.query(Vendor).filter(Vendor.id == bid.vendor_id).first()
    if not vendor:
        return

    # Check if a cost entry already exists for this vendor + event combo
    existing = (
        db.query(Cost)
        .filter(
            Cost.event_id == bid.event_id,
            Cost.vendor_id == bid.vendor_id,
        )
        .first()
    )

    if existing:
        # Update existing cost with the accepted bid amount
        existing.actual_amount = bid.bid_amount
        existing.description = f"Bid accepted from {vendor.name}"
    else:
        # Create a new cost entry for this accepted bid
        new_cost = Cost(
            event_id=bid.event_id,
            vendor_id=bid.vendor_id,
            category=vendor.category,
            description=f"Bid accepted from {vendor.name}",
            estimated_amount=bid.bid_amount,
            actual_amount=bid.bid_amount,
            is_paid=0,
        )
        db.add(new_cost)

    db.commit()


def _enrich_bid(bid: Bid) -> dict:
    data = {
        "id": bid.id,
        "event_id": bid.event_id,
        "vendor_id": bid.vendor_id,
        "bid_amount": bid.bid_amount,
        "description": bid.description,
        "status": bid.status,
        "submitted_at": bid.submitted_at,
        "notes": bid.notes,
        "vendor_name": bid.vendor.name if bid.vendor else None,
        "event_name": bid.event.name if bid.event else None,
    }
    return data


@router.get("/", response_model=List[BidResponse])
def get_bids(
    event_id: int = None,
    vendor_id: int = None,
    status: str = None,
    db: Session = Depends(get_db),
):
    query = db.query(Bid)
    if event_id:
        query = query.filter(Bid.event_id == event_id)
    if vendor_id:
        query = query.filter(Bid.vendor_id == vendor_id)
    if status:
        query = query.filter(Bid.status == status)
    bids = query.order_by(Bid.submitted_at.desc()).all()
    return [_enrich_bid(b) for b in bids]


@router.get("/{bid_id}", response_model=BidResponse)
def get_bid(bid_id: int, db: Session = Depends(get_db)):
    bid = db.query(Bid).filter(Bid.id == bid_id).first()
    if not bid:
        raise HTTPException(status_code=404, detail="Bid not found")
    return _enrich_bid(bid)


@router.post("/", response_model=BidResponse, status_code=201)
def create_bid(bid: BidCreate, db: Session = Depends(get_db)):
    if not db.query(Event).filter(Event.id == bid.event_id).first():
        raise HTTPException(status_code=404, detail="Event not found")
    if not db.query(Vendor).filter(Vendor.id == bid.vendor_id).first():
        raise HTTPException(status_code=404, detail="Vendor not found")
    db_bid = Bid(**bid.model_dump())
    db.add(db_bid)
    db.commit()
    db.refresh(db_bid)
    # If bid is created as Accepted, auto-link vendor to cost
    if db_bid.status == "Accepted":
        _link_vendor_to_cost(db, db_bid)
    return _enrich_bid(db_bid)


@router.put("/{bid_id}", response_model=BidResponse)
def update_bid(bid_id: int, bid: BidUpdate, db: Session = Depends(get_db)):
    db_bid = db.query(Bid).filter(Bid.id == bid_id).first()
    if not db_bid:
        raise HTTPException(status_code=404, detail="Bid not found")
    update_data = bid.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_bid, key, value)
    db.commit()
    db.refresh(db_bid)
    # When a bid is accepted, auto-create a cost entry linking the vendor
    if db_bid.status == "Accepted":
        _link_vendor_to_cost(db, db_bid)
    return _enrich_bid(db_bid)


@router.delete("/{bid_id}", status_code=204)
def delete_bid(bid_id: int, db: Session = Depends(get_db)):
    db_bid = db.query(Bid).filter(Bid.id == bid_id).first()
    if not db_bid:
        raise HTTPException(status_code=404, detail="Bid not found")
    db.delete(db_bid)
    db.commit()
