from fastapi import APIRouter, Response

from app.api.deps import DbSession, PageParams, set_total_count
from app.models import Event
from app.models.enums import EventStatus
from app.schemas.event import EventCreate, EventResponse, EventUpdate
from app.services import events as service

router = APIRouter(prefix="/api/events", tags=["Events"])


@router.get("/", response_model=list[EventResponse])
def list_events(
    db: DbSession,
    response: Response,
    page: PageParams,
    status: EventStatus | None = None,
    city: str | None = None,
) -> list[Event]:
    items, total = service.list_events(db, status=status, city=city, page=page)
    set_total_count(response, total)
    return items


@router.get("/{event_id}", response_model=EventResponse)
def get_event(event_id: int, db: DbSession) -> Event:
    return service.get_event(db, event_id)


@router.post("/", response_model=EventResponse, status_code=201)
def create_event(data: EventCreate, db: DbSession) -> Event:
    return service.create_event(db, data)


@router.put("/{event_id}", response_model=EventResponse)
def update_event(event_id: int, data: EventUpdate, db: DbSession) -> Event:
    return service.update_event(db, event_id, data)


@router.delete("/{event_id}", status_code=204)
def delete_event(event_id: int, db: DbSession) -> None:
    service.delete_event(db, event_id)
