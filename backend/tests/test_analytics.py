"""Analytics: the numbers the dashboard and the price-analysis page show."""

from typing import Any

import pytest
from fastapi.testclient import TestClient

from tests.conftest import days_from_now


@pytest.fixture
def scenario(
    client: TestClient, make_event: Any, make_vendor: Any, make_bid: Any
) -> dict[str, Any]:
    """Two events, three vendors, five bids (two accepted) and one manual cost."""
    wedding = make_event(name="Sharma Wedding", budget=1000000)
    reception = make_event(name="Kapoor Reception", budget=400000, event_date=days_from_now(90))
    caterer = make_vendor(name="Rajwada Caterers", category="Catering")
    rival = make_vendor(name="Annapurna Caterers", category="Catering")
    decor = make_vendor(name="Shubh Decorators", category="Decoration")

    make_bid(wedding["id"], caterer["id"], bid_amount=300000, status="Accepted")
    make_bid(wedding["id"], rival["id"], bid_amount=350000, status="Rejected")
    make_bid(wedding["id"], decor["id"], bid_amount=120000, status="Accepted")
    make_bid(reception["id"], caterer["id"], bid_amount=100000)
    make_bid(reception["id"], decor["id"], bid_amount=80000, status="Negotiating")
    client.post(
        "/api/costs/",
        json={
            "event_id": wedding["id"],
            "category": "Other",
            "description": "Mehendi artist",
            "estimated_amount": 20000,
            "actual_amount": 25000,
        },
    )
    return {"wedding": wedding, "reception": reception, "caterer": caterer, "rival": rival}


def test_dashboard_totals(client: TestClient, scenario: dict[str, Any]) -> None:
    stats = client.get("/api/analytics/dashboard").json()
    assert stats == {
        "total_events": 2,
        "total_vendors": 3,
        "total_bids": 5,
        "total_budget": 1400000,
        "total_estimated_cost": 440000,  # 300000 + 120000 + 20000: no budget rows double-counted
        "total_actual_cost": 445000,
        "budget_utilization": 31.79,  # 445000 / 1400000
        "pending_bids": 1,
        "accepted_bids": 2,
    }


def test_budget_overview_per_event(client: TestClient, scenario: dict[str, Any]) -> None:
    rows = {r["event_name"]: r for r in client.get("/api/analytics/budget").json()}
    assert rows["Sharma Wedding"] == {
        "event_id": scenario["wedding"]["id"],
        "event_name": "Sharma Wedding",
        "budget": 1000000,
        "estimated_cost": 440000,
        "actual_cost": 445000,
        "remaining": 555000,
        "utilization": 44.5,
    }
    assert rows["Kapoor Reception"]["actual_cost"] == 0
    assert rows["Kapoor Reception"]["remaining"] == 400000


def test_price_analysis_by_category(client: TestClient, scenario: dict[str, Any]) -> None:
    rows = {r["category"]: r for r in client.get("/api/analytics/price-analysis").json()}
    assert rows["Catering"] == {
        "category": "Catering",
        "avg_bid_amount": 250000,
        "min_bid_amount": 100000,
        "max_bid_amount": 350000,
        "total_bids": 3,
    }
    assert rows["Decoration"]["avg_bid_amount"] == 100000


def test_vendor_comparison_acceptance_rate(client: TestClient, scenario: dict[str, Any]) -> None:
    rows = client.get("/api/analytics/vendor-comparison", params={"category": "Catering"}).json()
    by_name = {r["vendor_name"]: r for r in rows}
    assert set(by_name) == {"Rajwada Caterers", "Annapurna Caterers"}
    assert by_name["Rajwada Caterers"]["acceptance_rate"] == 50
    assert by_name["Rajwada Caterers"]["avg_bid"] == 200000
    assert by_name["Annapurna Caterers"]["acceptance_rate"] == 0


def test_cost_breakdown_variance(client: TestClient, scenario: dict[str, Any]) -> None:
    rows = {r["category"]: r for r in client.get("/api/analytics/cost-breakdown").json()}
    assert rows["Other"]["variance"] == 5000
    assert rows["Catering"]["total_actual"] == 300000
    assert rows["Catering"]["count"] == 1


def test_empty_database_gives_zeroes(client: TestClient) -> None:
    stats = client.get("/api/analytics/dashboard").json()
    assert stats["budget_utilization"] == 0
    assert client.get("/api/analytics/price-analysis").json() == []
    assert client.get("/api/analytics/budget").json() == []


def test_recent_activity_lists_latest_bids_and_upcoming_events(
    client: TestClient, scenario: dict[str, Any]
) -> None:
    activity = client.get("/api/analytics/recent-activity").json()
    assert len(activity["recent_events"]) == 2
    assert len(activity["recent_bids"]) == 5
    assert activity["recent_bids"][0]["vendor_name"] == "Shubh Decorators"
    assert activity["recent_bids"][0]["bid_amount"] == 80000
    upcoming = [e["name"] for e in activity["upcoming_events"]]
    assert upcoming == ["Sharma Wedding", "Kapoor Reception"]
