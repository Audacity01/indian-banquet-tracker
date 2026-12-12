"""End-to-end smoke test against a running stack (Docker Compose or local), standard library only.

    python backend/scripts/smoke_test.py http://127.0.0.1:3000

Goes through the web container's nginx, so it checks the proxy, the API and the real database
together: every read endpoint, the SPA fallback, and one write flow that exercises the bid/cost
rules. CI runs it against SQL Server 2022 and against the SQLite "lite" profile. It cleans up the
rows it creates.
"""

from __future__ import annotations

import json
import sys
import time
import urllib.error
import urllib.request
from typing import Any

BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:3000"

READ_ENDPOINTS = [
    "/api/meta",
    "/api/events/",
    "/api/vendors/",
    "/api/bids/",
    "/api/costs/",
    "/api/analytics/dashboard",
    "/api/analytics/budget",
    "/api/analytics/price-analysis",
    "/api/analytics/vendor-comparison",
    "/api/analytics/cost-breakdown",
    "/api/analytics/recent-activity",
]


def call(method: str, path: str, body: dict[str, Any] | None = None) -> tuple[int, Any]:
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(  # noqa: S310 (the URL is the stack under test)
        BASE + path, data=data, method=method, headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as response:  # noqa: S310
            raw = response.read()
            status = response.status
    except urllib.error.HTTPError as error:
        raw, status = error.read(), error.code
    try:
        return status, json.loads(raw) if raw else None
    except json.JSONDecodeError:
        return status, raw.decode(errors="replace")


def expect(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)
    print(f"  ok  {message}")


def main() -> None:
    status, health = call("GET", "/health")
    expect(status == 200 and health["database"] == "ok", "GET /health reports the database ok")

    for path in READ_ENDPOINTS:
        status, _ = call("GET", path)
        expect(status == 200, f"GET {path} -> 200")

    status, events = call("GET", "/api/events/")
    expect(len(events) >= 1, "the demo data is there")

    status, page = call("GET", "/bids")
    expect(status == 200 and '<div id="root">' in page, "client-side routes serve the SPA")

    # FastAPI redirects /api/events to /api/events/; the redirect must keep the proxy's host:port.
    status, listed = call("GET", "/api/events")
    expect(status == 200 and isinstance(listed, list), "a redirect via the proxy keeps the port")

    suffix = str(int(time.time()))
    _, event = call(
        "POST",
        "/api/events/",
        {
            "name": f"स्मोक टेस्ट {suffix}",
            "event_type": "Engagement",
            "event_date": "2030-01-15T18:00:00",
            "budget": 150000.5,
        },
    )
    _, vendor = call(
        "POST", "/api/vendors/", {"name": f"Smoke Caterers {suffix}", "category": "Catering"}
    )
    expect(event["name"].startswith("स्मोक"), "Unicode text round-trips")
    try:
        status, bid = call(
            "POST",
            "/api/bids/",
            {"event_id": event["id"], "vendor_id": vendor["id"], "bid_amount": 99999.99},
        )
        expect(status == 201, "a bid is created")

        call("PUT", f"/api/bids/{bid['id']}", {"status": "Accepted"})
        _, costs = call("GET", f"/api/costs/?event_id={event['id']}")
        expect(
            len(costs) == 1
            and costs[0]["bid_id"] == bid["id"]
            and costs[0]["actual_amount"] == 99999.99,
            "accepting the bid creates exactly one cost, with an exact amount",
        )

        status, _ = call("DELETE", f"/api/costs/{costs[0]['id']}")
        expect(status == 409, "a bid's cost cannot be deleted directly")

        call("PUT", f"/api/bids/{bid['id']}", {"status": "Rejected"})
        _, costs = call("GET", f"/api/costs/?event_id={event['id']}")
        expect(costs == [], "rejecting the bid removes its cost")

        status, _ = call(
            "POST",
            "/api/bids/",
            {"event_id": event["id"], "vendor_id": vendor["id"], "bid_amount": 0},
        )
        expect(status == 422, "an invalid bid is rejected with 422")

        call("PUT", f"/api/bids/{bid['id']}", {"status": "Accepted"})
        _, costs = call("GET", f"/api/costs/?event_id={event['id']}")
        status, paid = call("PUT", f"/api/costs/{costs[0]['id']}", {"is_paid": True})
        expect(status == 200 and paid["payment_date"] is not None, "a paid cost gets a date")
        status, _ = call("DELETE", f"/api/vendors/{vendor['id']}")
        expect(status == 409, "a vendor with a paid cost cannot be deleted")
    finally:
        call("DELETE", f"/api/events/{event['id']}")
        call("DELETE", f"/api/vendors/{vendor['id']}")

    status, _ = call("GET", f"/api/events/{event['id']}")
    expect(status == 404, "deleting the event cleans up after the test")
    status, _ = call("GET", f"/api/vendors/{vendor['id']}")
    expect(status == 404, "and then the vendor can go too")
    print("smoke test passed")


if __name__ == "__main__":
    try:
        main()
    except (AssertionError, KeyError, TypeError, urllib.error.URLError) as failure:
        print(f"  FAIL {failure!r}", file=sys.stderr)
        sys.exit(1)
