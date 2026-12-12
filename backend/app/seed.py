"""Demo data: five events, eleven vendors, bids in every state and a few manual costs.

    uv run python -m app.seed

Every name is made up, phone numbers use a dummy range and e-mail addresses use the reserved
.example domain. The data goes through the service layer, so accepted bids create their costs
exactly as they do through the API. Event dates are relative to today, so the dashboard always
has upcoming events. Seeding is skipped when the database already has events.
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.session import create_db_engine, create_session_factory
from app.models import Event
from app.models.enums import BidStatus, Category, EventStatus, EventType
from app.schemas.bid import BidCreate
from app.schemas.cost import CostCreate
from app.schemas.event import EventCreate
from app.schemas.vendor import VendorCreate
from app.services import bids, costs, events, vendors

logger = logging.getLogger("app.seed")

VENDORS = [
    ("Rajwada Caterers", Category.CATERING, "Mahesh Agarwal", "Jaipur", 4.6),
    ("Annapurna Caterers", Category.CATERING, "Hetal Shah", "Ahmedabad", 4.2),
    ("Shubh Decorators", Category.DECORATION, "Ritu Saini", "Jaipur", 4.4),
    ("Phoolwari Florists", Category.FLORIST, "Aman Khurana", "Delhi", 4.1),
    ("Sheesh Mahal Banquets", Category.VENUE, "Vikram Rathore", "Jaipur", 4.7),
    ("Sagar Lawns", Category.VENUE, "Neha Kulkarni", "Mumbai", 4.0),
    ("Dhol Baaje Entertainment", Category.ENTERTAINMENT, "Gurpreet Sandhu", "Delhi", 4.3),
    ("Candid Clicks Studio", Category.PHOTOGRAPHY, "Farah Siddiqui", "Mumbai", 4.8),
    ("Royal Rides", Category.TRANSPORTATION, "Bhanu Pratap", "Jaipur", 3.9),
    ("Roshni Lights & Sound", Category.LIGHTING, "Kiran Patel", "Ahmedabad", 4.2),
    ("Mehendi by Meera", Category.OTHER, "Meera Joshi", "Jaipur", 4.9),
]

# name, type, days from today, venue, city, guests, budget (INR), status
EVENTS = [
    ("Sharma-Verma Wedding", EventType.WEDDING, 45, "Sheesh Mahal Banquets", "Jaipur", 450,
     2_800_000, EventStatus.CONFIRMED),
    ("Mehta Engagement", EventType.ENGAGEMENT, 20, "Hotel Sabarmati", "Ahmedabad", 180, 650_000,
     EventStatus.PLANNING),
    ("Kapoor Reception", EventType.RECEPTION, 75, "Sagar Lawns", "Mumbai", 300, 1_200_000,
     EventStatus.PLANNING),
    ("Iyer 25th Anniversary", EventType.ANNIVERSARY, 10, "Family home", "Chennai", 60, 300_000,
     EventStatus.CONFIRMED),
    ("Diwali Corporate Gala", EventType.CORPORATE, -40, "Lotus Convention Hall", "Delhi", 250,
     900_000, EventStatus.COMPLETED),
]  # fmt: skip

# event, vendor, amount (INR), status, what the bid covers
BIDS = [
    ("Sharma-Verma Wedding", "Rajwada Caterers", 950_000, BidStatus.ACCEPTED,
     "Three-day menu: mehendi lunch, sangeet dinner, wedding thali for 450"),
    ("Sharma-Verma Wedding", "Annapurna Caterers", 880_000, BidStatus.REJECTED,
     "Wedding dinner only, Gujarati thali"),
    ("Sharma-Verma Wedding", "Sheesh Mahal Banquets", 600_000, BidStatus.ACCEPTED,
     "Lawn and banquet hall, two days"),
    ("Sharma-Verma Wedding", "Shubh Decorators", 320_000, BidStatus.ACCEPTED,
     "Mandap, stage and entrance decor"),
    ("Sharma-Verma Wedding", "Phoolwari Florists", 110_000, BidStatus.NEGOTIATING,
     "Marigold and rose garlands, car decoration"),
    ("Sharma-Verma Wedding", "Candid Clicks Studio", 225_000, BidStatus.PENDING,
     "Candid photography, cinematic film, two albums"),
    ("Sharma-Verma Wedding", "Dhol Baaje Entertainment", 140_000, BidStatus.PENDING,
     "Baraat dhol, DJ for the sangeet"),
    ("Sharma-Verma Wedding", "Royal Rides", 85_000, BidStatus.ACCEPTED,
     "Vintage car and baraat ghodi"),
    ("Sharma-Verma Wedding", "Roshni Lights & Sound", 95_000, BidStatus.NEGOTIATING,
     "Fairy lights and sound for the lawn"),
    ("Mehta Engagement", "Annapurna Caterers", 210_000, BidStatus.ACCEPTED,
     "Dinner buffet for 180"),
    ("Mehta Engagement", "Rajwada Caterers", 245_000, BidStatus.REJECTED,
     "Dinner buffet with live counters"),
    ("Mehta Engagement", "Roshni Lights & Sound", 60_000, BidStatus.PENDING,
     "Stage lighting"),
    ("Mehta Engagement", "Candid Clicks Studio", 90_000, BidStatus.NEGOTIATING,
     "Photography, one album"),
    ("Kapoor Reception", "Sagar Lawns", 450_000, BidStatus.PENDING,
     "Sea-facing lawn, one evening"),
    ("Kapoor Reception", "Candid Clicks Studio", 160_000, BidStatus.PENDING,
     "Photography and highlights film"),
    ("Kapoor Reception", "Dhol Baaje Entertainment", 120_000, BidStatus.NEGOTIATING,
     "Live band and DJ"),
    ("Kapoor Reception", "Shubh Decorators", 200_000, BidStatus.PENDING,
     "Stage and table decor"),
    ("Iyer 25th Anniversary", "Phoolwari Florists", 45_000, BidStatus.ACCEPTED,
     "Jasmine and lotus arrangements"),
    ("Diwali Corporate Gala", "Annapurna Caterers", 340_000, BidStatus.ACCEPTED,
     "Dinner and mithai counter for 250"),
    ("Diwali Corporate Gala", "Roshni Lights & Sound", 180_000, BidStatus.ACCEPTED,
     "Diya installation, stage lighting and sound"),
    ("Diwali Corporate Gala", "Dhol Baaje Entertainment", 150_000, BidStatus.ACCEPTED,
     "Folk dance troupe and DJ"),
]  # fmt: skip

# event, vendor (or None), description, estimated, actual, paid
MANUAL_COSTS = [
    ("Sharma-Verma Wedding", "Mehendi by Meera", "Mehendi for the bride and family", 75_000,
     80_000, True),
    ("Sharma-Verma Wedding", None, "Wedding cards and shagun envelopes", 60_000, 54_500, True),
    ("Sharma-Verma Wedding", None, "Pandit dakshina and puja samagri", 31_000, 0, False),
    ("Diwali Corporate Gala", None, "Return gifts (dry fruit boxes)", 125_000, 132_000, True),
]  # fmt: skip

# Accepted bids whose cost has been paid: (event, vendor)
PAID_BIDS = {
    ("Sharma-Verma Wedding", "Sheesh Mahal Banquets"),
    ("Diwali Corporate Gala", "Annapurna Caterers"),
    ("Diwali Corporate Gala", "Roshni Lights & Sound"),
    ("Diwali Corporate Gala", "Dhol Baaje Entertainment"),
}


def seed(db: Session, today: datetime | None = None) -> bool:
    """Insert the demo data. Returns False (and changes nothing) if any event already exists."""
    if db.scalar(select(func.count(Event.id))):
        logger.info("seed skipped: the database already has events")
        return False

    base = (today or datetime.now()).replace(hour=19, minute=0, second=0, microsecond=0)
    vendor_ids: dict[str, int] = {}
    for index, (name, category, contact, city, rating) in enumerate(VENDORS, start=1):
        vendor = vendors.create_vendor(
            db,
            VendorCreate(
                name=name,
                category=category,
                contact_person=contact,
                phone=f"+91 90000 {index:05d}",
                email=f"bookings@{name.split()[0].lower()}.example",
                city=city,
                rating=rating,
            ),
        )
        vendor_ids[name] = vendor.id

    event_ids: dict[str, int] = {}
    for name, event_type, days, venue, city, guests, budget, status in EVENTS:
        event = events.create_event(
            db,
            EventCreate(
                name=name,
                event_type=event_type,
                event_date=base + timedelta(days=days),
                venue=venue,
                city=city,
                guest_count=guests,
                budget=Decimal(budget),
                status=status,
            ),
        )
        event_ids[name] = event.id

    for event_name, vendor_name, amount, bid_status, description in BIDS:
        bid = bids.create_bid(
            db,
            BidCreate(
                event_id=event_ids[event_name],
                vendor_id=vendor_ids[vendor_name],
                bid_amount=Decimal(amount),
                status=bid_status,
                description=description,
            ),
        )
        if (event_name, vendor_name) in PAID_BIDS and bid.cost is not None:
            costs.mark_paid(db, bid.cost.id, paid_on=base - timedelta(days=7))

    for event_name, payee, description, estimated, actual, paid in MANUAL_COSTS:
        cost = costs.create_cost(
            db,
            CostCreate(
                event_id=event_ids[event_name],
                vendor_id=vendor_ids[payee] if payee else None,
                category=Category.OTHER,
                description=description,
                estimated_amount=Decimal(estimated),
                actual_amount=Decimal(actual),
            ),
        )
        if paid:
            costs.mark_paid(db, cost.id, paid_on=base - timedelta(days=3))

    logger.info(
        "seeded demo data",
        extra={"events": len(EVENTS), "vendors": len(VENDORS), "bids": len(BIDS)},
    )
    return True


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    engine = create_db_engine(get_settings().sqlalchemy_url)
    try:
        with create_session_factory(engine)() as db:
            seed(db)
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
