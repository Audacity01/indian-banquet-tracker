"""Initial schema: events, vendors, bids and costs.

Revision ID: 0001
Revises:
Create Date: 2026-12-12

Written to run unchanged on SQL Server and SQLite. Constraint names follow the naming convention in
app/db/base.py. Foreign keys have no ON DELETE action: SQL Server rejects the multiple cascade paths
(event -> bid -> cost and event -> cost), so the ORM deletes children first, in one transaction.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

CATEGORIES = (
    "Catering",
    "Decoration",
    "Venue",
    "Entertainment",
    "Photography",
    "Transportation",
    "Florist",
    "Lighting",
    "Other",
)
EVENT_TYPES = (
    "Wedding",
    "Engagement",
    "Reception",
    "Birthday",
    "Anniversary",
    "Corporate",
    "Festival",
    "Other",
)
EVENT_STATUSES = ("Planning", "Confirmed", "In Progress", "Completed", "Cancelled")
BID_STATUSES = ("Pending", "Negotiating", "Accepted", "Rejected")


def one_of(column: str, values: tuple[str, ...], name: str) -> sa.CheckConstraint:
    allowed = ", ".join(f"'{value}'" for value in values)
    return sa.CheckConstraint(f"{column} IN ({allowed})", name=op.f(name))


def timestamps() -> list[sa.Column[object]]:
    return [
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=True),
    ]


def upgrade() -> None:
    op.create_table(
        "events",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.Unicode(200), nullable=False),
        sa.Column("event_type", sa.String(30), nullable=False),
        sa.Column("description", sa.UnicodeText(), nullable=True),
        sa.Column("event_date", sa.DateTime(), nullable=False),
        sa.Column("venue", sa.Unicode(200), nullable=True),
        sa.Column("city", sa.Unicode(100), nullable=True),
        sa.Column("guest_count", sa.Integer(), nullable=False),
        sa.Column("budget", sa.Numeric(12, 2), nullable=False),
        sa.Column("status", sa.String(30), nullable=False),
        *timestamps(),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_events")),
        sa.CheckConstraint("budget >= 0", name=op.f("ck_events_budget_non_negative")),
        sa.CheckConstraint("guest_count >= 0", name=op.f("ck_events_guest_count_non_negative")),
        one_of("event_type", EVENT_TYPES, "ck_events_event_type"),
        one_of("status", EVENT_STATUSES, "ck_events_event_status"),
    )
    op.create_index(op.f("ix_events_event_date"), "events", ["event_date"])

    op.create_table(
        "vendors",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.Unicode(200), nullable=False),
        sa.Column("category", sa.String(30), nullable=False),
        sa.Column("contact_person", sa.Unicode(200), nullable=True),
        sa.Column("phone", sa.String(20), nullable=True),
        sa.Column("email", sa.String(254), nullable=True),
        sa.Column("address", sa.Unicode(500), nullable=True),
        sa.Column("city", sa.Unicode(100), nullable=True),
        sa.Column("rating", sa.Float(), nullable=False),
        *timestamps(),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_vendors")),
        sa.CheckConstraint("rating >= 0 AND rating <= 5", name=op.f("ck_vendors_rating_range")),
        one_of("category", CATEGORIES, "ck_vendors_category"),
    )

    op.create_table(
        "bids",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("event_id", sa.Integer(), nullable=False),
        sa.Column("vendor_id", sa.Integer(), nullable=False),
        sa.Column("bid_amount", sa.Numeric(12, 2), nullable=False),
        sa.Column("description", sa.UnicodeText(), nullable=True),
        sa.Column("status", sa.String(30), nullable=False),
        sa.Column("submitted_at", sa.DateTime(), server_default=sa.func.now(), nullable=True),
        sa.Column("notes", sa.UnicodeText(), nullable=True),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_bids")),
        sa.ForeignKeyConstraint(["event_id"], ["events.id"], name=op.f("fk_bids_event_id_events")),
        sa.ForeignKeyConstraint(
            ["vendor_id"], ["vendors.id"], name=op.f("fk_bids_vendor_id_vendors")
        ),
        sa.CheckConstraint("bid_amount > 0", name=op.f("ck_bids_bid_amount_positive")),
        one_of("status", BID_STATUSES, "ck_bids_bid_status"),
    )
    op.create_index(op.f("ix_bids_event_id"), "bids", ["event_id"])
    op.create_index(op.f("ix_bids_vendor_id"), "bids", ["vendor_id"])

    op.create_table(
        "costs",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("event_id", sa.Integer(), nullable=False),
        sa.Column("vendor_id", sa.Integer(), nullable=True),
        sa.Column("bid_id", sa.Integer(), nullable=True),
        sa.Column("category", sa.String(30), nullable=False),
        sa.Column("description", sa.Unicode(500), nullable=True),
        sa.Column("estimated_amount", sa.Numeric(12, 2), nullable=False),
        sa.Column("actual_amount", sa.Numeric(12, 2), nullable=False),
        sa.Column("is_paid", sa.Boolean(), nullable=False),
        sa.Column("payment_date", sa.DateTime(), nullable=True),
        *timestamps(),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_costs")),
        sa.ForeignKeyConstraint(["event_id"], ["events.id"], name=op.f("fk_costs_event_id_events")),
        sa.ForeignKeyConstraint(
            ["vendor_id"], ["vendors.id"], name=op.f("fk_costs_vendor_id_vendors")
        ),
        sa.ForeignKeyConstraint(["bid_id"], ["bids.id"], name=op.f("fk_costs_bid_id_bids")),
        sa.CheckConstraint(
            "estimated_amount >= 0 AND actual_amount >= 0",
            name=op.f("ck_costs_amounts_non_negative"),
        ),
        one_of("category", CATEGORIES, "ck_costs_category"),
    )
    op.create_index(op.f("ix_costs_event_id"), "costs", ["event_id"])
    op.create_index(op.f("ix_costs_vendor_id"), "costs", ["vendor_id"])
    op.create_index(
        op.f("uq_costs_bid_id"),
        "costs",
        ["bid_id"],
        unique=True,
        mssql_where=sa.text("bid_id IS NOT NULL"),
        sqlite_where=sa.text("bid_id IS NOT NULL"),
    )


def downgrade() -> None:
    op.drop_table("costs")
    op.drop_table("bids")
    op.drop_table("vendors")
    op.drop_table("events")
