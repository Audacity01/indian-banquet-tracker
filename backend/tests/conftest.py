from collections.abc import Iterator
from datetime import datetime, timedelta
from typing import Any

import pytest
from fastapi.testclient import TestClient

import app.models  # noqa: F401  (registers the tables)
from app.core.config import Settings
from app.db.base import Base
from app.main import create_app


def days_from_now(days: int) -> str:
    """An ISO date-time relative to today, so "upcoming" stays upcoming whenever the tests run."""
    return (datetime.now() + timedelta(days=days)).replace(microsecond=0).isoformat()


@pytest.fixture
def settings() -> Settings:
    # An in-memory SQLite database per test; _env_file=None ignores any local .env file.
    return Settings(database_url="sqlite://", _env_file=None)  # type: ignore[call-arg]


@pytest.fixture
def client(settings: Settings) -> Iterator[TestClient]:
    application = create_app(settings)
    # Tests build the schema from the models (fast); test_migrations.py checks that the
    # Alembic migrations produce the same schema.
    Base.metadata.create_all(application.state.engine)
    with TestClient(application) as test_client:
        yield test_client


@pytest.fixture
def make_event(client: TestClient) -> Any:
    def _make(**overrides: Any) -> dict[str, Any]:
        payload = {
            "name": "Sharma Wedding",
            "event_type": "Wedding",
            "event_date": days_from_now(60),
            "venue": "Sheesh Mahal Banquets",
            "city": "Jaipur",
            "guest_count": 400,
            "budget": 1500000,
        } | overrides
        response = client.post("/api/events/", json=payload)
        assert response.status_code == 201, response.text
        return dict(response.json())

    return _make


@pytest.fixture
def make_vendor(client: TestClient) -> Any:
    def _make(**overrides: Any) -> dict[str, Any]:
        payload = {"name": "Rajwada Caterers", "category": "Catering", "rating": 4.5} | overrides
        response = client.post("/api/vendors/", json=payload)
        assert response.status_code == 201, response.text
        return dict(response.json())

    return _make


@pytest.fixture
def make_bid(client: TestClient) -> Any:
    def _make(event_id: int, vendor_id: int, **overrides: Any) -> dict[str, Any]:
        payload = {"event_id": event_id, "vendor_id": vendor_id, "bid_amount": 250000} | overrides
        response = client.post("/api/bids/", json=payload)
        assert response.status_code == 201, response.text
        return dict(response.json())

    return _make
