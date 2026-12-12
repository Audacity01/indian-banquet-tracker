from datetime import datetime

from pydantic import BaseModel, ConfigDict


class VendorCreate(BaseModel):
    name: str
    category: str
    contact_person: str | None = None
    phone: str | None = None
    email: str | None = None
    address: str | None = None
    city: str | None = None
    rating: float = 0.0


class VendorUpdate(BaseModel):
    name: str | None = None
    category: str | None = None
    contact_person: str | None = None
    phone: str | None = None
    email: str | None = None
    address: str | None = None
    city: str | None = None
    rating: float | None = None


class VendorResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    category: str
    contact_person: str | None
    phone: str | None
    email: str | None
    address: str | None
    city: str | None
    rating: float
    created_at: datetime | None
    updated_at: datetime | None
