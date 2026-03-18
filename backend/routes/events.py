from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from models import Event, Cost
from schemas import EventCreate, EventUpdate, EventResponse

router = APIRouter(prefix="/api/events", tags=["Events"])


def _sync_event_cost(db: Session, event: Event):
    """
    Auto-create or update a cost entry for the event's overall budget.
    This ensures every event with a budget shows up in the Costs page.
    The cost category is set to the event_type (e.g. Wedding, Engagement).
    """
    if event.budget and event.budget > 0:
        # Look for an existing auto-created cost for this event
        existing_cost = (
            db.query(Cost)
            .filter(Cost.event_id == event.id, Cost.description == f"[Auto] Budget for {event.name}")
            .first()
        )
        if existing_cost:
            # Update the existing cost if budget changed
            existing_cost.estimated_amount = event.budget
            existing_cost.category = event.event_type
            existing_cost.description = f"[Auto] Budget for {event.name}"
        else:
            # Create a new cost entry for this event
            new_cost = Cost(
                event_id=event.id,
                vendor_id=None,
                category=event.event_type,
                description=f"[Auto] Budget for {event.name}",
                estimated_amount=event.budget,
                actual_amount=0.0,
                is_paid=0,
            )
            db.add(new_cost)
        db.commit()


@router.get("/", response_model=List[EventResponse])
def get_events(status: str = None, city: str = None, db: Session = Depends(get_db)):
    query = db.query(Event)
    if status:
        query = query.filter(Event.status == status)
    if city:
        query = query.filter(Event.city.ilike(f"%{city}%"))
    return query.order_by(Event.event_date.desc()).all()


@router.get("/{event_id}", response_model=EventResponse)
def get_event(event_id: int, db: Session = Depends(get_db)):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    return event


@router.post("/", response_model=EventResponse, status_code=201)
def create_event(event: EventCreate, db: Session = Depends(get_db)):
    db_event = Event(**event.model_dump())
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    # Auto-create a cost entry for this event's budget
    _sync_event_cost(db, db_event)
    db.refresh(db_event)
    return db_event


@router.put("/{event_id}", response_model=EventResponse)
def update_event(event_id: int, event: EventUpdate, db: Session = Depends(get_db)):
    db_event = db.query(Event).filter(Event.id == event_id).first()
    if not db_event:
        raise HTTPException(status_code=404, detail="Event not found")
    update_data = event.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_event, key, value)
    db.commit()
    db.refresh(db_event)
    # Sync the auto-created cost entry with updated budget
    _sync_event_cost(db, db_event)
    db.refresh(db_event)
    return db_event


@router.delete("/{event_id}", status_code=204)
def delete_event(event_id: int, db: Session = Depends(get_db)):
    db_event = db.query(Event).filter(Event.id == event_id).first()
    if not db_event:
        raise HTTPException(status_code=404, detail="Event not found")
    # Costs are auto-deleted via cascade relationship
    db.delete(db_event)
    db.commit()
