from fastapi import APIRouter, Response

from app.api.deps import DbSession, PageParams, set_total_count
from app.models import Vendor
from app.models.enums import Category
from app.schemas.vendor import VendorCreate, VendorResponse, VendorUpdate
from app.services import vendors as service

router = APIRouter(prefix="/api/vendors", tags=["Vendors"])


@router.get("/", response_model=list[VendorResponse])
def list_vendors(
    db: DbSession,
    response: Response,
    page: PageParams,
    category: Category | None = None,
    city: str | None = None,
) -> list[Vendor]:
    items, total = service.list_vendors(db, category=category, city=city, page=page)
    set_total_count(response, total)
    return items


@router.get("/{vendor_id}", response_model=VendorResponse)
def get_vendor(vendor_id: int, db: DbSession) -> Vendor:
    return service.get_vendor(db, vendor_id)


@router.post("/", response_model=VendorResponse, status_code=201)
def create_vendor(data: VendorCreate, db: DbSession) -> Vendor:
    return service.create_vendor(db, data)


@router.put("/{vendor_id}", response_model=VendorResponse)
def update_vendor(vendor_id: int, data: VendorUpdate, db: DbSession) -> Vendor:
    return service.update_vendor(db, vendor_id, data)


@router.delete("/{vendor_id}", status_code=204)
def delete_vendor(vendor_id: int, db: DbSession) -> None:
    service.delete_vendor(db, vendor_id)
