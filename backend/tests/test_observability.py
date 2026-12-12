"""Health check, metadata, request ids, error responses and the log format."""

import json
import logging
from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy.exc import IntegrityError, OperationalError

from app.core.config import Settings
from app.core.logging import JsonFormatter, RequestIdFilter, configure_logging, request_id_var
from app.main import create_app


def test_health_reports_the_database(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok", "version": "1.0.0"}


def test_health_is_503_when_the_database_is_unreachable(tmp_path: Path) -> None:
    unreachable = f"sqlite:///{tmp_path / 'missing-dir' / 'banquet.db'}"
    settings = Settings(database_url=unreachable, _env_file=None)  # type: ignore[call-arg]
    with TestClient(create_app(settings)) as client:
        response = client.get("/health")
    assert response.status_code == 503
    assert response.json()["database"] == "unavailable"


def test_meta_serves_the_vocabularies(client: TestClient) -> None:
    meta = client.get("/api/meta").json()
    assert meta["categories"][0] == "Catering"
    assert meta["categories"][-1] == "Other"
    assert "Miscellaneous" not in meta["categories"]
    assert meta["event_statuses"] == [
        "Planning",
        "Confirmed",
        "In Progress",
        "Completed",
        "Cancelled",
    ]
    assert meta["bid_statuses"] == ["Pending", "Negotiating", "Accepted", "Rejected"]
    assert "Wedding" in meta["event_types"]


def test_request_id_is_echoed_or_generated(client: TestClient) -> None:
    echoed = client.get("/api/meta", headers={"X-Request-ID": "abc-123"})
    assert echoed.headers["X-Request-ID"] == "abc-123"

    generated = client.get("/api/meta", headers={"X-Request-ID": "not valid!\n"})
    assert len(generated.headers["X-Request-ID"]) == 32


def test_unhandled_errors_become_a_json_500(client: TestClient) -> None:
    def boom() -> None:
        raise RuntimeError("something broke")

    client.app.add_api_route("/boom", boom)  # type: ignore[attr-defined]
    response = client.get("/boom", headers={"X-Request-ID": "req-42"})
    assert response.status_code == 500
    assert response.json() == {"detail": "Internal server error", "request_id": "req-42"}
    assert "something broke" not in response.text


def test_database_errors_map_to_409_and_503(client: TestClient) -> None:
    def conflict() -> None:
        raise IntegrityError("INSERT ...", {}, Exception("duplicate key"))

    def down() -> None:
        raise OperationalError("SELECT 1", {}, Exception("connection refused"))

    client.app.add_api_route("/conflict", conflict)  # type: ignore[attr-defined]
    client.app.add_api_route("/down", down)  # type: ignore[attr-defined]
    assert client.get("/conflict").status_code == 409
    assert client.get("/down").status_code == 503


def test_json_log_lines_carry_the_request_id_and_extras() -> None:
    record = logging.LogRecord("app.request", logging.INFO, __file__, 1, "GET %s", ("/x",), None)
    record.status = 200
    token = request_id_var.set("req-7")
    try:
        RequestIdFilter().filter(record)
    finally:
        request_id_var.reset(token)

    line = json.loads(JsonFormatter().format(record))
    assert line["message"] == "GET /x"
    assert line["level"] == "INFO"
    assert line["request_id"] == "req-7"
    assert line["status"] == 200


def test_configure_logging_is_idempotent() -> None:
    configure_logging("DEBUG", "text")
    configure_logging("INFO", "json")
    ours = [h for h in logging.getLogger().handlers if h.get_name() == "app-structured"]
    assert len(ours) == 1
    assert isinstance(ours[0].formatter, JsonFormatter)
    assert logging.getLogger().level == logging.INFO
