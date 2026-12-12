"""Query counts and pagination: lists stay at a fixed number of queries however many rows exist."""

from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from fastapi.testclient import TestClient
from sqlalchemy import Engine, event


@contextmanager
def count_queries(engine: Engine) -> Iterator[list[str]]:
    statements: list[str] = []

    def record(_conn: Any, _cursor: Any, statement: str, *_args: Any) -> None:
        statements.append(statement)

    event.listen(engine, "before_cursor_execute", record)
    try:
        yield statements
    finally:
        event.remove(engine, "before_cursor_execute", record)


def seed_bids(make_event: Any, make_vendor: Any, make_bid: Any, count: int) -> None:
    for i in range(count):
        event_ = make_event(name=f"Event {i}")
        vendor = make_vendor(name=f"Vendor {i}")
        make_bid(event_["id"], vendor["id"], status="Accepted")


def test_bid_and_cost_lists_do_not_query_per_row(
    client: TestClient, make_event: Any, make_vendor: Any, make_bid: Any
) -> None:
    engine = client.app.state.engine  # type: ignore[attr-defined]
    seed_bids(make_event, make_vendor, make_bid, 2)
    with count_queries(engine) as few:
        client.get("/api/bids/")
        client.get("/api/costs/")

    seed_bids(make_event, make_vendor, make_bid, 8)
    with count_queries(engine) as many:
        assert len(client.get("/api/bids/").json()) == 10
        assert len(client.get("/api/costs/").json()) == 10

    assert len(many) == len(few)


def test_vendor_comparison_is_a_single_query(
    client: TestClient, make_event: Any, make_vendor: Any, make_bid: Any
) -> None:
    seed_bids(make_event, make_vendor, make_bid, 5)
    with count_queries(client.app.state.engine) as statements:  # type: ignore[attr-defined]
        assert len(client.get("/api/analytics/vendor-comparison").json()) == 5
    assert len(statements) == 1


def test_lists_are_paginated_with_a_total_header(client: TestClient, make_vendor: Any) -> None:
    for name in ("Asha", "Bela", "Chandni", "Diya", "Esha"):
        make_vendor(name=f"{name} Decorators", category="Decoration")

    first = client.get("/api/vendors/", params={"limit": 2})
    assert first.headers["X-Total-Count"] == "5"
    assert [v["name"] for v in first.json()] == ["Asha Decorators", "Bela Decorators"]

    last = client.get("/api/vendors/", params={"limit": 2, "offset": 4})
    assert [v["name"] for v in last.json()] == ["Esha Decorators"]

    assert client.get("/api/vendors/", params={"limit": 0}).status_code == 422
    assert client.get("/api/vendors/", params={"limit": 501}).status_code == 422
