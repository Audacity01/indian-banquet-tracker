from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Cost, Event
from app.schemas.event import EventCreate, EventUpdate
from app.services.errors import NotFoundError


def _sync_event_cost(db: Session, event: Event) -> None:
    """Keep an "[Auto] Budget" cost row in step with the event budget (shown on the Costs page)."""
    if not event.budget or event.budget <= 0:
        return
    description = f"[Auto] Budget for {event.name}"
    existing = db.scalars(
        select(Cost).where(Cost.event_id == event.id, Cost.description == description)
    ).first()
    if existing:
        existing.estimated_amount = event.budget
        existing.category = event.event_type
    else:
        db.add(
            Cost(
                event_id=event.id,
                category=event.event_type,
                description=description,
                estimated_amount=event.budget,
                actual_amount=0.0,
                is_paid=0,
            )
        )
    db.commit()


def list_events(db: Session, status: str | None = None, city: str | None = None) -> list[Event]:
    query = select(Event)
    if status:
        query = query.where(Event.status == status)
    if city:
        query = query.where(Event.city.ilike(f"%{city}%"))
    return list(db.scalars(query.order_by(Event.event_date.desc())))


def get_event(db: Session, event_id: int) -> Event:
    event = db.get(Event, event_id)
    if event is None:
        raise NotFoundError("Event not found")
    return event


def create_event(db: Session, data: EventCreate) -> Event:
    event = Event(**data.model_dump())
    db.add(event)
    db.commit()
    db.refresh(event)
    _sync_event_cost(db, event)
    db.refresh(event)
    return event


def update_event(db: Session, event_id: int, data: EventUpdate) -> Event:
    event = get_event(db, event_id)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(event, key, value)
    db.commit()
    db.refresh(event)
    _sync_event_cost(db, event)
    db.refresh(event)
    return event


def delete_event(db: Session, event_id: int) -> None:
    db.delete(get_event(db, event_id))
    db.commit()
