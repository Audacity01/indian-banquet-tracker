from datetime import datetime
from typing import ClassVar

from pydantic import EmailStr, Field

from app.models.enums import Category
from app.schemas.common import (
    City,
    Name,
    PartialUpdate,
    Payload,
    Phone,
    Rating,
    Response,
    ShortText,
)


class VendorCreate(Payload):
    name: Name
    category: Category
    contact_person: ShortText | None = None
    phone: Phone | None = None
    email: EmailStr | None = None
    address: str | None = Field(default=None, max_length=500)
    city: City | None = None
    rating: Rating = 0.0


class VendorUpdate(PartialUpdate):
    required_fields: ClassVar[frozenset[str]] = frozenset({"name", "category", "rating"})

    name: Name | None = None
    category: Category | None = None
    contact_person: ShortText | None = None
    phone: Phone | None = None
    email: EmailStr | None = None
    address: str | None = Field(default=None, max_length=500)
    city: City | None = None
    rating: Rating | None = None


class VendorResponse(Response):
    id: int
    name: str
    category: Category
    contact_person: str | None
    phone: str | None
    email: str | None
    address: str | None
    city: str | None
    rating: float
    created_at: datetime | None
    updated_at: datetime | None
