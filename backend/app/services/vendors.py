"""Vendors. Deleting one takes its bids and unpaid costs with it; one with a paid cost is kept."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Cost, Vendor
from app.models.enums import Category
from app.schemas.vendor import VendorCreate, VendorUpdate
from app.services.errors import ConflictError, NotFoundError
from app.services.pagination import Page, paginate


def list_vendors(
    db: Session,
    category: Category | None = None,
    city: str | None = None,
    page: Page = Page(),
) -> tuple[list[Vendor], int]:
    query = select(Vendor)
    if category:
        query = query.where(Vendor.category == category)
    if city:
        query = query.where(Vendor.city.ilike(f"%{city}%"))
    return paginate(db, query.order_by(Vendor.name, Vendor.id), page)


def get_vendor(db: Session, vendor_id: int) -> Vendor:
    vendor = db.get(Vendor, vendor_id)
    if vendor is None:
        raise NotFoundError("Vendor not found")
    return vendor


def create_vendor(db: Session, data: VendorCreate) -> Vendor:
    vendor = Vendor(**data.model_dump())
    db.add(vendor)
    db.commit()
    db.refresh(vendor)
    return vendor


def update_vendor(db: Session, vendor_id: int, data: VendorUpdate) -> Vendor:
    vendor = get_vendor(db, vendor_id)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(vendor, key, value)
    db.commit()
    db.refresh(vendor)
    return vendor


def delete_vendor(db: Session, vendor_id: int) -> None:
    """Deletes the vendor with its bids and unpaid costs (ORM cascade, one transaction).

    A paid cost is settled money and stays on its event's books, so a vendor with any paid cost
    is kept (409), just as a bid whose cost is paid cannot be deleted.
    """
    vendor = get_vendor(db, vendor_id)
    # The bare column, not .is_(True): SQL Server has no boolean type and rejects "is_paid IS 1".
    paid = db.scalar(select(func.count(Cost.id)).where(Cost.vendor_id == vendor_id, Cost.is_paid))
    if paid:
        raise ConflictError(
            f"This vendor has {paid} paid cost{'s' if paid > 1 else ''}; a paid cost stays on its "
            "event's books, so the vendor cannot be deleted."
        )
    db.delete(vendor)
    db.commit()
