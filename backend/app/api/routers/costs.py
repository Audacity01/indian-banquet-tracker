from fastapi import APIRouter, Response

from app.api.deps import DbSession, PageParams, set_total_count
from app.models import Cost
from app.models.enums import Category
from app.schemas.cost import CostCreate, CostResponse, CostUpdate
from app.services import costs as service

router = APIRouter(prefix="/api/costs", tags=["Costs"])


@router.get("/", response_model=list[CostResponse])
def list_costs(
    db: DbSession,
    response: Response,
    page: PageParams,
    event_id: int | None = None,
    category: Category | None = None,
    is_paid: bool | None = None,
) -> list[Cost]:
    items, total = service.list_costs(
        db, event_id=event_id, category=category, is_paid=is_paid, page=page
    )
    set_total_count(response, total)
    return items


@router.get("/{cost_id}", response_model=CostResponse)
def get_cost(cost_id: int, db: DbSession) -> Cost:
    return service.get_cost(db, cost_id)


@router.post("/", response_model=CostResponse, status_code=201)
def create_cost(data: CostCreate, db: DbSession) -> Cost:
    return service.create_cost(db, data)


@router.put("/{cost_id}", response_model=CostResponse)
def update_cost(cost_id: int, data: CostUpdate, db: DbSession) -> Cost:
    return service.update_cost(db, cost_id, data)


@router.delete("/{cost_id}", status_code=204)
def delete_cost(cost_id: int, db: DbSession) -> None:
    service.delete_cost(db, cost_id)
