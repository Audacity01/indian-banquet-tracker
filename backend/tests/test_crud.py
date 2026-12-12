"""Create, read, update and delete for each resource, plus the 404s."""

from typing import Any

import pytest
from fastapi.testclient import TestClient


def test_event_crud(client: TestClient, make_event: Any) -> None:
    event = make_event()
    assert event["name"] == "Sharma Wedding"
    assert event["status"] == "Planning"

    assert client.get(f"/api/events/{event['id']}").json()["city"] == "Jaipur"
    assert [e["id"] for e in client.get("/api/events/").json()] == [event["id"]]

    updated = client.put(f"/api/events/{event['id']}", json={"guest_count": 450})
    assert updated.status_code == 200
    assert updated.json()["guest_count"] == 450

    assert client.delete(f"/api/events/{event['id']}").status_code == 204
    assert client.get(f"/api/events/{event['id']}").status_code == 404


def test_vendor_crud(client: TestClient, make_vendor: Any) -> None:
    vendor = make_vendor(city="Jaipur")
    assert client.get(f"/api/vendors/{vendor['id']}").json()["category"] == "Catering"

    updated = client.put(f"/api/vendors/{vendor['id']}", json={"rating": 3.5})
    assert updated.json()["rating"] == 3.5

    assert client.get("/api/vendors/", params={"city": "jai"}).json()[0]["id"] == vendor["id"]
    assert client.delete(f"/api/vendors/{vendor['id']}").status_code == 204
    assert client.get(f"/api/vendors/{vendor['id']}").status_code == 404


def test_bid_crud(client: TestClient, make_event: Any, make_vendor: Any, make_bid: Any) -> None:
    event, vendor = make_event(), make_vendor()
    bid = make_bid(event["id"], vendor["id"])
    assert bid["vendor_name"] == "Rajwada Caterers"
    assert bid["event_name"] == "Sharma Wedding"
    assert bid["status"] == "Pending"

    updated = client.put(f"/api/bids/{bid['id']}", json={"bid_amount": 240000})
    assert updated.json()["bid_amount"] == 240000

    listed = client.get("/api/bids/", params={"event_id": event["id"]}).json()
    assert [b["id"] for b in listed] == [bid["id"]]

    assert client.delete(f"/api/bids/{bid['id']}").status_code == 204
    assert client.get(f"/api/bids/{bid['id']}").status_code == 404


def test_cost_crud(client: TestClient, make_event: Any, make_vendor: Any) -> None:
    event, vendor = make_event(budget=0), make_vendor()
    payload = {
        "event_id": event["id"],
        "vendor_id": vendor["id"],
        "category": "Catering",
        "description": "Advance for the sangeet dinner",
        "estimated_amount": 50000,
        "actual_amount": 52000,
    }
    created = client.post("/api/costs/", json=payload)
    assert created.status_code == 201
    cost = created.json()
    assert cost["vendor_name"] == "Rajwada Caterers"

    updated = client.put(f"/api/costs/{cost['id']}", json={"description": "Sangeet dinner"})
    assert updated.json()["description"] == "Sangeet dinner"

    assert client.delete(f"/api/costs/{cost['id']}").status_code == 204
    assert client.get(f"/api/costs/{cost['id']}").status_code == 404


@pytest.mark.parametrize("resource", ["events", "vendors", "bids", "costs"])
def test_unknown_id_is_404(client: TestClient, resource: str) -> None:
    assert client.get(f"/api/{resource}/999").status_code == 404
    assert client.delete(f"/api/{resource}/999").status_code == 404


def test_bid_for_unknown_event_or_vendor_is_404(client: TestClient, make_vendor: Any) -> None:
    vendor = make_vendor()
    response = client.post(
        "/api/bids/", json={"event_id": 42, "vendor_id": vendor["id"], "bid_amount": 1}
    )
    assert response.status_code == 404
    assert response.json() == {"detail": "Event not found"}
