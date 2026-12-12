"""Shared field types and base classes for request and response bodies."""

from decimal import Decimal
from typing import Annotated, Any, ClassVar, Self

from pydantic import BaseModel, ConfigDict, Field, PlainSerializer, model_validator

# Money is exact (Decimal, NUMERIC(12,2) in the database) but travels as a JSON number.
Money = Annotated[Decimal, PlainSerializer(float, return_type=float, when_used="json")]
NonNegativeMoney = Annotated[Money, Field(ge=0, max_digits=12, decimal_places=2)]
PositiveMoney = Annotated[Money, Field(gt=0, max_digits=12, decimal_places=2)]

Name = Annotated[str, Field(min_length=1, max_length=200)]
ShortText = Annotated[str, Field(max_length=200)]
City = Annotated[str, Field(max_length=100)]
LongText = Annotated[str, Field(max_length=2000)]
Phone = Annotated[str, Field(pattern=r"^[0-9+()\-\s]{7,20}$")]
Rating = Annotated[float, Field(ge=0, le=5)]


class Payload(BaseModel):
    """A request body. Surrounding whitespace is stripped and blank strings count as null."""

    model_config = ConfigDict(str_strip_whitespace=True)

    @model_validator(mode="before")
    @classmethod
    def _blank_strings_to_none(cls, data: Any) -> Any:
        if isinstance(data, dict):
            return {
                key: None if isinstance(value, str) and not value.strip() else value
                for key, value in data.items()
            }
        return data


class PartialUpdate(Payload):
    """A PUT body: every field is optional, but NOT NULL columns refuse an explicit null."""

    required_fields: ClassVar[frozenset[str]] = frozenset()

    @model_validator(mode="after")
    def _no_null_for_required(self) -> Self:
        nulls = sorted(
            name
            for name in self.model_fields_set & self.required_fields
            if getattr(self, name) is None
        )
        if nulls:
            raise ValueError(f"{', '.join(nulls)} cannot be null")
        return self


class Response(BaseModel):
    model_config = ConfigDict(from_attributes=True)
