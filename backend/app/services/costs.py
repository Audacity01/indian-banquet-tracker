"""Costs: manual entries, plus the ones accepted bids create (see app/services/bids.py)."""

from datetime import datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models import Cost, Event, Vendor
from app.models.enums import Category
from app.schemas.cost import CostCreate, CostUpdate
from app.services.errors import ConflictError, NotFoundError
from app.services.pagination import Page, paginate


def _apply_payment_rules(
    values: dict[str, Any], was_paid: bool = False, paid_on: datetime | None = None
) -> None:
    """A paid cost always has a payment date (today if none is given); an unpaid one has none."""
    if not values.get("is_paid", was_paid):
        values["payment_date"] = None
    elif values.get("payment_date", paid_on) is None:
        values["payment_date"] = datetime.now().replace(microsecond=0)


def list_costs(
    db: Session,
    event_id: int | None = None,
    category: Category | None = None,
    is_paid: bool | None = None,
    page: Page = Page(),
) -> tuple[list[Cost], int]:
    query = select(Cost).options(selectinload(Cost.vendor), selectinload(Cost.event))
    if event_id:
        query = query.where(Cost.event_id == event_id)
    if category:
        query = query.where(Cost.category == category)
    if is_paid is not None:
        query = query.where(Cost.is_paid == is_paid)
    return paginate(db, query.order_by(Cost.created_at.desc(), Cost.id.desc()), page)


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
    values = data.model_dump()
    _apply_payment_rules(values)
    cost = Cost(**values)
    db.add(cost)
    db.commit()
    db.refresh(cost)
    return cost


def update_cost(db: Session, cost_id: int, data: CostUpdate) -> Cost:
    cost = get_cost(db, cost_id)
    changes = data.model_dump(exclude_unset=True)
    if cost.bid_id is not None and changes.get("vendor_id", cost.vendor_id) != cost.vendor_id:
        raise ConflictError("This cost comes from an accepted bid; its vendor cannot change.")
    if changes.get("vendor_id") and db.get(Vendor, changes["vendor_id"]) is None:
        raise NotFoundError("Vendor not found")
    _apply_payment_rules(changes, was_paid=cost.is_paid, paid_on=cost.payment_date)
    for key, value in changes.items():
        setattr(cost, key, value)
    db.commit()
    db.refresh(cost)
    return cost


def mark_paid(db: Session, cost_id: int, paid_on: datetime | None = None) -> Cost:
    return update_cost(db, cost_id, CostUpdate(is_paid=True, payment_date=paid_on))


def delete_cost(db: Session, cost_id: int) -> None:
    cost = get_cost(db, cost_id)
    if cost.bid_id is not None:
        raise ConflictError(
            "This cost comes from an accepted bid; change or delete the bid instead."
        )
    db.delete(cost)
    db.commit()
