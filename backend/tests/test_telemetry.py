"""Telemetry is opt-in, and when it is on, requests and SQL statements become spans."""

from collections.abc import Iterator
from typing import Any

import pytest
from fastapi.testclient import TestClient
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

import app.models  # noqa: F401
from app.core import telemetry
from app.core.config import Settings
from app.db.base import Base
from app.main import create_app


def make_settings(**values: Any) -> Settings:
    return Settings(database_url="sqlite://", _env_file=None, **values)  # type: ignore[call-arg]


def test_disabled_by_default(client: TestClient) -> None:
    assert client.app.state.telemetry == "disabled"  # type: ignore[attr-defined]


def test_connection_string_turns_on_azure_monitor(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: dict[str, Any] = {}
    monkeypatch.setattr(
        "azure.monitor.opentelemetry.configure_azure_monitor",
        lambda **kwargs: calls.update(kwargs),
    )
    monkeypatch.setattr(telemetry, "instrument", lambda *args, **kwargs: calls.update(hooked=True))
    connection_string = "InstrumentationKey=00000000-0000-0000-0000-000000000000"

    application = create_app(make_settings(applicationinsights_connection_string=connection_string))

    assert application.state.telemetry == "azure-monitor"
    assert calls["connection_string"] == connection_string
    assert calls["logger_name"] == "app"
    assert calls["resource"].attributes["service.name"] == "banquet-tracker-api"
    assert calls["hooked"] is True


def test_console_exporter_is_opt_in(monkeypatch: pytest.MonkeyPatch) -> None:
    providers: list[object] = []
    monkeypatch.setattr("opentelemetry.trace.set_tracer_provider", providers.append)
    monkeypatch.setattr(telemetry, "instrument", lambda *args, **kwargs: None)

    application = create_app(make_settings(otel_console_exporter=True))

    assert application.state.telemetry == "console"
    assert len(providers) == 1


@pytest.fixture
def spans() -> Iterator[InMemorySpanExporter]:
    exporter = InMemorySpanExporter()
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    application = create_app(make_settings())
    Base.metadata.create_all(application.state.engine)
    telemetry.instrument(application, application.state.engine, provider)
    try:
        with TestClient(application) as client:
            client.get("/api/events/")
            client.get("/health")
        yield exporter
    finally:
        SQLAlchemyInstrumentor().uninstrument()


def test_requests_and_queries_become_spans(spans: InMemorySpanExporter) -> None:
    names = [span.name for span in spans.get_finished_spans()]
    assert any(name.startswith("GET /api/events") for name in names)
    assert any(name.startswith("SELECT") for name in names)
    assert not any("/health" in name for name in names)
