from fastapi import APIRouter
from pydantic import BaseModel

from app.models.enums import BidStatus, Category, EventStatus, EventType

router = APIRouter(prefix="/api", tags=["Meta"])


class MetaResponse(BaseModel):
    """The fixed vocabularies, in display order. The frontend builds its dropdowns from these."""

    categories: list[Category]
    event_types: list[EventType]
    event_statuses: list[EventStatus]
    bid_statuses: list[BidStatus]


@router.get("/meta", response_model=MetaResponse)
def meta() -> MetaResponse:
    return MetaResponse(
        categories=list(Category),
        event_types=list(EventType),
        event_statuses=list(EventStatus),
        bid_statuses=list(BidStatus),
    )
