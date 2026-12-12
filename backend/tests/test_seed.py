"""The demo data goes through the business rules and is inserted only once."""

from pathlib import Path

from fastapi.testclient import TestClient

from app import bootstrap
from app.core.config import Settings
from app.main import create_app


def test_bootstrap_seeds_once_and_the_numbers_add_up(tmp_path: Path) -> None:
    settings = Settings(database_url=f"sqlite:///{tmp_path / 'demo.db'}", _env_file=None)  # type: ignore[call-arg]
    bootstrap.run(settings, seed_demo_data=True)
    bootstrap.run(settings, seed_demo_data=True)  # second run: migrations are current, seed skips

    with TestClient(create_app(settings)) as client:
        stats = client.get("/api/analytics/dashboard").json()
        costs = client.get("/api/costs/").json()
        activity = client.get("/api/analytics/recent-activity").json()

    assert stats["total_events"] == 5
    assert stats["total_vendors"] == 11
    assert stats["total_bids"] == 21
    assert stats["accepted_bids"] == 9
    # One cost per accepted bid, plus four manual costs.
    assert len(costs) == 9 + 4
    assert sum(1 for c in costs if c["bid_id"] is not None) == 9
    assert all(c["payment_date"] for c in costs if c["is_paid"])
    # The completed gala is in the past; the other four events are upcoming.
    assert len(activity["upcoming_events"]) == 4
