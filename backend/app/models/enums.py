"""The fixed vocabularies. GET /api/meta serves them, so the frontend never keeps its own copy."""

from enum import StrEnum

from sqlalchemy import Enum


class Category(StrEnum):
    """What a vendor supplies; costs use the same list."""

    CATERING = "Catering"
    DECORATION = "Decoration"
    VENUE = "Venue"
    ENTERTAINMENT = "Entertainment"
    PHOTOGRAPHY = "Photography"
    TRANSPORTATION = "Transportation"
    FLORIST = "Florist"
    LIGHTING = "Lighting"
    OTHER = "Other"


class EventType(StrEnum):
    WEDDING = "Wedding"
    ENGAGEMENT = "Engagement"
    RECEPTION = "Reception"
    BIRTHDAY = "Birthday"
    ANNIVERSARY = "Anniversary"
    CORPORATE = "Corporate"
    FESTIVAL = "Festival"
    OTHER = "Other"


class EventStatus(StrEnum):
    PLANNING = "Planning"
    CONFIRMED = "Confirmed"
    IN_PROGRESS = "In Progress"
    COMPLETED = "Completed"
    CANCELLED = "Cancelled"


class BidStatus(StrEnum):
    PENDING = "Pending"
    NEGOTIATING = "Negotiating"
    ACCEPTED = "Accepted"
    REJECTED = "Rejected"


def enum_column(enum_class: type[StrEnum], name: str) -> Enum:
    """A VARCHAR column with a CHECK constraint that stores the enum's values ("In Progress")."""
    return Enum(
        enum_class,
        name=name,
        native_enum=False,
        create_constraint=True,
        length=30,
        values_callable=lambda members: [member.value for member in members],
        validate_strings=True,
    )
