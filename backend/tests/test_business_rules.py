"""The rules that tie events, bids and costs together."""

from typing import Any

from fastapi.testclient import TestClient


def costs_of(client: TestClient, event_id: int) -> list[dict[str, Any]]:
    return list(client.get("/api/costs/", params={"event_id": event_id}).json())


def test_event_budget_is_not_stored_as_a_cost(client: TestClient, make_event: Any) -> None:
    event = make_event(budget=1500000)
    assert costs_of(client, event["id"]) == []


def test_renaming_an_event_duplicates_nothing(client: TestClient, make_event: Any) -> None:
    event = make_event(budget=1500000)
    renamed = client.put(f"/api/events/{event['id']}", json={"name": "Sharma-Verma Wedding"})
    rebudgeted = client.put(f"/api/events/{event['id']}", json={"budget": 1800000})
    assert renamed.status_code == rebudgeted.status_code == 200
    assert costs_of(client, event["id"]) == []
    assert len(client.get("/api/events/").json()) == 1


def test_accepting_a_bid_creates_exactly_one_cost(
    client: TestClient, make_event: Any, make_vendor: Any, make_bid: Any
) -> None:
    event, vendor = make_event(), make_vendor()
    bid = make_bid(event["id"], vendor["id"], bid_amount=320000)

    client.put(f"/api/bids/{bid['id']}", json={"status": "Accepted"})
    client.put(f"/api/bids/{bid['id']}", json={"status": "Accepted", "notes": "signed"})

    costs = costs_of(client, event["id"])
    assert len(costs) == 1
    assert costs[0]["bid_id"] == bid["id"]
    assert costs[0]["vendor_id"] == vendor["id"]
    assert costs[0]["category"] == "Catering"
    assert costs[0]["estimated_amount"] == costs[0]["actual_amount"] == 320000


def test_bid_created_as_accepted_creates_its_cost(
    client: TestClient, make_event: Any, make_vendor: Any, make_bid: Any
) -> None:
    event, vendor = make_event(), make_vendor()
    bid = make_bid(event["id"], vendor["id"], status="Accepted")
    assert [c["bid_id"] for c in costs_of(client, event["id"])] == [bid["id"]]


def test_two_accepted_bids_from_one_vendor_are_two_costs(
    client: TestClient, make_event: Any, make_vendor: Any, make_bid: Any
) -> None:
    event, vendor = make_event(), make_vendor()
    make_bid(event["id"], vendor["id"], bid_amount=100000, status="Accepted")
    make_bid(event["id"], vendor["id"], bid_amount=40000, status="Accepted")
    amounts = sorted(c["actual_amount"] for c in costs_of(client, event["id"]))
    assert amounts == [40000, 100000]


def test_changing_an_accepted_bid_amount_updates_its_cost(
    client: TestClient, make_event: Any, make_vendor: Any, make_bid: Any
) -> None:
    event, vendor = make_event(), make_vendor()
    bid = make_bid(event["id"], vendor["id"], status="Accepted")
    client.put(f"/api/bids/{bid['id']}", json={"bid_amount": 275000})
    [cost] = costs_of(client, event["id"])
    assert cost["estimated_amount"] == cost["actual_amount"] == 275000


def test_leaving_accepted_reverses_the_cost(
    client: TestClient, make_event: Any, make_vendor: Any, make_bid: Any
) -> None:
    event, vendor = make_event(), make_vendor()
    bid = make_bid(event["id"], vendor["id"], status="Accepted")
    assert len(costs_of(client, event["id"])) == 1

    response = client.put(f"/api/bids/{bid['id']}", json={"status": "Negotiating"})
    assert response.status_code == 200
    assert costs_of(client, event["id"]) == []

    client.put(f"/api/bids/{bid['id']}", json={"status": "Accepted"})
    assert len(costs_of(client, event["id"])) == 1


def test_a_paid_cost_blocks_reversal(
    client: TestClient, make_event: Any, make_vendor: Any, make_bid: Any
) -> None:
    event, vendor = make_event(), make_vendor()
    bid = make_bid(event["id"], vendor["id"], status="Accepted")
    [cost] = costs_of(client, event["id"])
    client.put(f"/api/costs/{cost['id']}", json={"is_paid": True})

    for request in (
        lambda: client.put(f"/api/bids/{bid['id']}", json={"status": "Rejected"}),
        lambda: client.put(f"/api/bids/{bid['id']}", json={"bid_amount": 1}),
        lambda: client.delete(f"/api/bids/{bid['id']}"),
    ):
        response = request()
        assert response.status_code == 409
        assert "already paid" in response.json()["detail"]

    # Nothing changed: the failed requests rolled back.
    assert client.get(f"/api/bids/{bid['id']}").json()["status"] == "Accepted"
    assert len(costs_of(client, event["id"])) == 1


def test_deleting_an_accepted_bid_removes_its_cost(
    client: TestClient, make_event: Any, make_vendor: Any, make_bid: Any
) -> None:
    event, vendor = make_event(), make_vendor()
    bid = make_bid(event["id"], vendor["id"], status="Accepted")
    assert client.delete(f"/api/bids/{bid['id']}").status_code == 204
    assert costs_of(client, event["id"]) == []


def test_a_bid_cost_cannot_be_deleted_or_moved_directly(
    client: TestClient, make_event: Any, make_vendor: Any, make_bid: Any
) -> None:
    event, vendor, other = make_event(), make_vendor(), make_vendor(name="Shubh Decorators")
    make_bid(event["id"], vendor["id"], status="Accepted")
    [cost] = costs_of(client, event["id"])
    assert client.delete(f"/api/costs/{cost['id']}").status_code == 409
    moved = client.put(f"/api/costs/{cost['id']}", json={"vendor_id": other["id"]})
    assert moved.status_code == 409
    # Payment details can still be recorded on it.
    assert client.put(f"/api/costs/{cost['id']}", json={"is_paid": True}).status_code == 200


def test_deleting_an_event_cascades_to_bids_and_costs(
    client: TestClient, make_event: Any, make_vendor: Any, make_bid: Any
) -> None:
    event, vendor = make_event(), make_vendor()
    make_bid(event["id"], vendor["id"], status="Accepted")
    make_bid(event["id"], vendor["id"])
    client.post(
        "/api/costs/",
        json={"event_id": event["id"], "category": "Other", "estimated_amount": 5000},
    )

    assert client.delete(f"/api/events/{event['id']}").status_code == 204
    assert client.get("/api/bids/").json() == []
    assert client.get("/api/costs/").json() == []
    assert client.get(f"/api/vendors/{vendor['id']}").status_code == 200


def test_deleting_a_vendor_cascades_to_its_bids_and_costs(
    client: TestClient, make_event: Any, make_vendor: Any, make_bid: Any
) -> None:
    event, vendor, keeper = make_event(), make_vendor(), make_vendor(name="Shubh Decorators")
    make_bid(event["id"], vendor["id"], status="Accepted")
    make_bid(event["id"], keeper["id"], status="Accepted")

    assert client.delete(f"/api/vendors/{vendor['id']}").status_code == 204
    assert [b["vendor_id"] for b in client.get("/api/bids/").json()] == [keeper["id"]]
    assert [c["vendor_id"] for c in costs_of(client, event["id"])] == [keeper["id"]]


def test_a_vendor_with_a_paid_cost_cannot_be_deleted(
    client: TestClient, make_event: Any, make_vendor: Any, make_bid: Any
) -> None:
    event, vendor = make_event(), make_vendor()
    bid = make_bid(event["id"], vendor["id"], status="Accepted")
    manual = client.post(
        "/api/costs/",
        json={
            "event_id": event["id"],
            "vendor_id": vendor["id"],
            "category": "Catering",
            "actual_amount": 15000,
            "is_paid": True,
        },
    ).json()

    response = client.delete(f"/api/vendors/{vendor['id']}")
    assert response.status_code == 409
    assert "1 paid cost;" in response.json()["detail"]
    # Nothing was removed: the vendor, its bid and both costs are still there.
    assert client.get(f"/api/vendors/{vendor['id']}").status_code == 200
    assert client.get(f"/api/bids/{bid['id']}").status_code == 200
    assert len(costs_of(client, event["id"])) == 2

    # Once the payment is undone, the vendor goes, with its bid and costs.
    client.put(f"/api/costs/{manual['id']}", json={"is_paid": False})
    assert client.delete(f"/api/vendors/{vendor['id']}").status_code == 204
    assert costs_of(client, event["id"]) == []
