from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from models import Cost, Event, Vendor
from schemas import CostCreate, CostUpdate, CostResponse

router = APIRouter(prefix="/api/costs", tags=["Costs"])


def _enrich_cost(cost: Cost) -> dict:
    return {
        "id": cost.id,
        "event_id": cost.event_id,
        "vendor_id": cost.vendor_id,
        "category": cost.category,
        "description": cost.description,
        "estimated_amount": cost.estimated_amount,
        "actual_amount": cost.actual_amount,
        "is_paid": cost.is_paid,
        "payment_date": cost.payment_date,
        "created_at": cost.created_at,
        "updated_at": cost.updated_at,
        "vendor_name": cost.vendor.name if cost.vendor else None,
        "event_name": cost.event.name if cost.event else None,
    }


@router.get("/", response_model=List[CostResponse])
def get_costs(
    event_id: int = None,
    category: str = None,
    is_paid: int = None,
    db: Session = Depends(get_db),
):
    query = db.query(Cost)
    if event_id:
        query = query.filter(Cost.event_id == event_id)
    if category:
        query = query.filter(Cost.category == category)
    if is_paid is not None:
        query = query.filter(Cost.is_paid == is_paid)
    costs = query.order_by(Cost.created_at.desc()).all()
    return [_enrich_cost(c) for c in costs]


@router.get("/{cost_id}", response_model=CostResponse)
def get_cost(cost_id: int, db: Session = Depends(get_db)):
    cost = db.query(Cost).filter(Cost.id == cost_id).first()
    if not cost:
        raise HTTPException(status_code=404, detail="Cost not found")
    return _enrich_cost(cost)


@router.post("/", response_model=CostResponse, status_code=201)
def create_cost(cost: CostCreate, db: Session = Depends(get_db)):
    if not db.query(Event).filter(Event.id == cost.event_id).first():
        raise HTTPException(status_code=404, detail="Event not found")
    if cost.vendor_id and not db.query(Vendor).filter(Vendor.id == cost.vendor_id).first():
        raise HTTPException(status_code=404, detail="Vendor not found")
    db_cost = Cost(**cost.model_dump())
    db.add(db_cost)
    db.commit()
    db.refresh(db_cost)
    return _enrich_cost(db_cost)


@router.put("/{cost_id}", response_model=CostResponse)
def update_cost(cost_id: int, cost: CostUpdate, db: Session = Depends(get_db)):
    db_cost = db.query(Cost).filter(Cost.id == cost_id).first()
    if not db_cost:
        raise HTTPException(status_code=404, detail="Cost not found")
    update_data = cost.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_cost, key, value)
    db.commit()
    db.refresh(db_cost)
    return _enrich_cost(db_cost)


@router.delete("/{cost_id}", status_code=204)
def delete_cost(cost_id: int, db: Session = Depends(get_db)):
    db_cost = db.query(Cost).filter(Cost.id == cost_id).first()
    if not db_cost:
        raise HTTPException(status_code=404, detail="Cost not found")
    db.delete(db_cost)
    db.commit()
