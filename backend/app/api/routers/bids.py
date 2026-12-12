from fastapi import APIRouter, Response

from app.api.deps import DbSession, PageParams, set_total_count
from app.models import Bid
from app.models.enums import BidStatus
from app.schemas.bid import BidCreate, BidResponse, BidUpdate
from app.services import bids as service

router = APIRouter(prefix="/api/bids", tags=["Bids"])


@router.get("/", response_model=list[BidResponse])
def list_bids(
    db: DbSession,
    response: Response,
    page: PageParams,
    event_id: int | None = None,
    vendor_id: int | None = None,
    status: BidStatus | None = None,
) -> list[Bid]:
    items, total = service.list_bids(
        db, event_id=event_id, vendor_id=vendor_id, status=status, page=page
    )
    set_total_count(response, total)
    return items


@router.get("/{bid_id}", response_model=BidResponse)
def get_bid(bid_id: int, db: DbSession) -> Bid:
    return service.get_bid(db, bid_id)


@router.post("/", response_model=BidResponse, status_code=201)
def create_bid(data: BidCreate, db: DbSession) -> Bid:
    return service.create_bid(db, data)


@router.put("/{bid_id}", response_model=BidResponse)
def update_bid(bid_id: int, data: BidUpdate, db: DbSession) -> Bid:
    return service.update_bid(db, bid_id, data)


@router.delete("/{bid_id}", status_code=204)
def delete_bid(bid_id: int, db: DbSession) -> None:
    service.delete_bid(db, bid_id)
