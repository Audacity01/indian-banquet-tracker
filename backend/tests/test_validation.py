"""Invalid payloads are rejected with 422 before they reach the database."""

from typing import Any

import pytest
from fastapi.testclient import TestClient

EVENT = {"name": "Iyer Anniversary", "event_type": "Anniversary", "event_date": "2027-01-20T19:00"}


@pytest.mark.parametrize(
    "overrides",
    [
        {"name": ""},
        {"name": "   "},
        {"name": "x" * 201},
        {"event_type": "Sangeet"},
        {"status": "Done"},
        {"budget": -1},
        {"budget": 10.555},
        {"guest_count": -5},
        {"event_date": "next Friday"},
    ],
)
def test_invalid_event_is_rejected(client: TestClient, overrides: dict[str, Any]) -> None:
    assert client.post("/api/events/", json=EVENT | overrides).status_code == 422


@pytest.mark.parametrize(
    "overrides",
    [
        {"rating": 6},
        {"rating": -0.5},
        {"email": "not-an-email"},
        {"phone": "call me"},
        {"category": "Miscellaneous"},
    ],
)
def test_invalid_vendor_is_rejected(client: TestClient, overrides: dict[str, Any]) -> None:
    payload = {"name": "Gulmohar Florists", "category": "Florist"} | overrides
    assert client.post("/api/vendors/", json=payload).status_code == 422


@pytest.mark.parametrize("amount", [0, -100, 12.345, 10**13])
def test_bid_amount_must_be_positive_money(
    client: TestClient, make_event: Any, make_vendor: Any, amount: float
) -> None:
    event, vendor = make_event(), make_vendor()
    payload = {"event_id": event["id"], "vendor_id": vendor["id"], "bid_amount": amount}
    assert client.post("/api/bids/", json=payload).status_code == 422


def test_cost_needs_an_amount(client: TestClient, make_event: Any) -> None:
    event = make_event()
    response = client.post("/api/costs/", json={"event_id": event["id"], "category": "Venue"})
    assert response.status_code == 422
    assert "estimated or an actual amount" in response.text


def test_update_refuses_null_for_required_fields(client: TestClient, make_event: Any) -> None:
    event = make_event()
    response = client.put(f"/api/events/{event['id']}", json={"name": None, "venue": None})
    assert response.status_code == 422
    assert "name cannot be null" in response.text


def test_blank_optional_strings_become_null(client: TestClient) -> None:
    payload = {"name": "  Candid Clicks  ", "category": "Photography", "email": "", "phone": ""}
    vendor = client.post("/api/vendors/", json=payload).json()
    assert vendor["name"] == "Candid Clicks"
    assert vendor["email"] is None
    assert vendor["phone"] is None


def test_enum_filters_are_validated(client: TestClient) -> None:
    assert client.get("/api/events/", params={"status": "Done"}).status_code == 422
    assert client.get("/api/vendors/", params={"category": "Catering"}).status_code == 200


def test_money_is_exact_and_serialised_as_a_number(client: TestClient, make_event: Any) -> None:
    event = make_event(budget=1234567.89)
    assert event["budget"] == 1234567.89
    updated = client.put(f"/api/events/{event['id']}", json={"budget": "0.10"}).json()
    assert updated["budget"] == 0.1


def test_unicode_text_round_trips(client: TestClient, make_event: Any) -> None:
    event = make_event(name="शर्मा परिवार विवाह", city="जयपुर")
    assert client.get(f"/api/events/{event['id']}").json()["name"] == "शर्मा परिवार विवाह"


def test_paying_a_cost_records_the_date_and_unpaying_clears_it(
    client: TestClient, make_event: Any
) -> None:
    event = make_event()
    cost = client.post(
        "/api/costs/",
        json={"event_id": event["id"], "category": "Venue", "estimated_amount": 90000},
    ).json()
    assert cost["is_paid"] is False
    assert cost["payment_date"] is None

    paid = client.put(f"/api/costs/{cost['id']}", json={"is_paid": True}).json()
    assert paid["is_paid"] is True
    assert paid["payment_date"] is not None

    # Clearing the date of a paid cost puts today's date back: paid always means dated.
    cleared = client.put(f"/api/costs/{cost['id']}", json={"payment_date": None}).json()
    assert cleared["payment_date"] is not None

    unpaid = client.put(f"/api/costs/{cost['id']}", json={"is_paid": False}).json()
    assert unpaid["payment_date"] is None

    listed = client.get("/api/costs/", params={"is_paid": "false"}).json()
    assert [c["id"] for c in listed] == [cost["id"]]
