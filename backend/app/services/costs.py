from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Cost, Event, Vendor
from app.schemas.cost import CostCreate, CostUpdate
from app.services.errors import ConflictError, NotFoundError


def list_costs(
    db: Session,
    event_id: int | None = None,
    category: str | None = None,
    is_paid: int | None = None,
) -> list[Cost]:
    query = select(Cost)
    if event_id:
        query = query.where(Cost.event_id == event_id)
    if category:
        query = query.where(Cost.category == category)
    if is_paid is not None:
        query = query.where(Cost.is_paid == is_paid)
    return list(db.scalars(query.order_by(Cost.created_at.desc(), Cost.id.desc())))


def get_cost(db: Session, cost_id: int) -> Cost:
    cost = db.get(Cost, cost_id)
    if cost is None:
        raise NotFoundError("Cost not found")
    return cost


def create_cost(db: Session, data: CostCreate) -> Cost:
    if db.get(Event, data.event_id) is None:
        raise NotFoundError("Event not found")
    if data.vendor_id and db.get(Vendor, data.vendor_id) is None:
        raise NotFoundError("Vendor not found")
    cost = Cost(**data.model_dump())
    db.add(cost)
    db.commit()
    db.refresh(cost)
    return cost


def update_cost(db: Session, cost_id: int, data: CostUpdate) -> Cost:
    cost = get_cost(db, cost_id)
    changes = data.model_dump(exclude_unset=True)
    if cost.bid_id is not None and changes.get("vendor_id", cost.vendor_id) != cost.vendor_id:
        raise ConflictError("This cost comes from an accepted bid; its vendor cannot change.")
    if (
        "vendor_id" in changes
        and changes["vendor_id"]
        and db.get(Vendor, changes["vendor_id"]) is None
    ):
        raise NotFoundError("Vendor not found")
    for key, value in changes.items():
        setattr(cost, key, value)
    db.commit()
    db.refresh(cost)
    return cost


def delete_cost(db: Session, cost_id: int) -> None:
    cost = get_cost(db, cost_id)
    if cost.bid_id is not None:
        raise ConflictError(
            "This cost comes from an accepted bid; change or delete the bid instead."
        )
    db.delete(cost)
    db.commit()
