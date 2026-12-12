"""The Alembic migrations build exactly the schema the models describe."""

from pathlib import Path

from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from fastapi.testclient import TestClient
from sqlalchemy import inspect
from sqlalchemy.engine import make_url

from app import bootstrap
from app.core.config import Settings
from app.db.base import Base
from app.db.session import create_db_engine
from app.main import create_app


def sqlite_settings(tmp_path: Path) -> Settings:
    return Settings(database_url=f"sqlite:///{tmp_path / 'banquet.db'}", _env_file=None)  # type: ignore[call-arg]


def test_upgrade_matches_the_models(tmp_path: Path) -> None:
    settings = sqlite_settings(tmp_path)
    bootstrap.run(settings)

    engine = create_db_engine(settings.sqlalchemy_url)
    with engine.connect() as connection:
        diff = compare_metadata(MigrationContext.configure(connection), Base.metadata)
        indexes = {i["name"] for i in inspect(connection).get_indexes("costs")}
    engine.dispose()

    assert diff == []
    assert "uq_costs_bid_id" in indexes


def test_api_runs_on_the_migrated_schema(tmp_path: Path) -> None:
    settings = sqlite_settings(tmp_path)
    bootstrap.run(settings)
    with TestClient(create_app(settings)) as client:
        event = client.post(
            "/api/events/",
            json={
                "name": "Mehta Engagement",
                "event_type": "Engagement",
                "event_date": "2027-04-02",
            },
        )
        assert event.status_code == 201
        manual = {"event_id": event.json()["id"], "category": "Venue", "estimated_amount": 1}
        # Several manual costs (bid_id NULL) coexist with the unique index on bid_id.
        assert client.post("/api/costs/", json=manual).status_code == 201
        assert client.post("/api/costs/", json=manual).status_code == 201


def test_downgrade_removes_every_table(tmp_path: Path) -> None:
    settings = sqlite_settings(tmp_path)
    bootstrap.run(settings)
    command.downgrade(bootstrap.alembic_config(settings.sqlalchemy_url), "base")

    engine = create_db_engine(settings.sqlalchemy_url)
    assert set(inspect(engine).get_table_names()) == {"alembic_version"}
    engine.dispose()


def test_create_database_is_a_no_op_for_sqlite(tmp_path: Path) -> None:
    bootstrap.ensure_database(make_url(f"sqlite:///{tmp_path / 'x.db'}"))
    assert not (tmp_path / "x.db").exists()
