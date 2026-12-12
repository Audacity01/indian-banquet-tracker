from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Vendor
from app.models.enums import Category
from app.schemas.vendor import VendorCreate, VendorUpdate
from app.services.errors import NotFoundError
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
    db.delete(get_vendor(db, vendor_id))
    db.commit()
