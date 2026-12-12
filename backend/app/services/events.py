"""Events. The budget lives on the event only; analytics compares it with the event's costs."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Event
from app.models.enums import EventStatus
from app.schemas.event import EventCreate, EventUpdate
from app.services.errors import NotFoundError
from app.services.pagination import Page, paginate


def list_events(
    db: Session,
    status: EventStatus | None = None,
    city: str | None = None,
    page: Page = Page(),
) -> tuple[list[Event], int]:
    query = select(Event)
    if status:
        query = query.where(Event.status == status)
    if city:
        query = query.where(Event.city.ilike(f"%{city}%"))
    return paginate(db, query.order_by(Event.event_date.desc(), Event.id.desc()), page)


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
    return event


def update_event(db: Session, event_id: int, data: EventUpdate) -> Event:
    event = get_event(db, event_id)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(event, key, value)
    db.commit()
    db.refresh(event)
    return event


def delete_event(db: Session, event_id: int) -> None:
    """Deletes the event with its bids and costs (ORM cascade, one transaction)."""
    db.delete(get_event(db, event_id))
    db.commit()
