# Changelog

All notable changes are listed here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and the project uses [Semantic Versioning](https://semver.org/).

## [1.0.0] - 2026-12-12

The first versioned release: the March 2026 prototype, restructured and hardened.

### Changed

- Backend split into an `app` package (settings, models, schemas, services, routers) with an app factory;
  dependencies upgraded (current FastAPI, SQLAlchemy 2.0, pydantic-settings instead of python-dotenv) and
  locked with uv.
- Money is `NUMERIC(12,2)`/`Decimal`, `is_paid` is a boolean, and categories, event types and statuses are
  enum columns with CHECK constraints; requests are validated (amounts, rating, e-mail, lengths).
- The schema is managed by Alembic (`python -m app.bootstrap`) instead of `create_all` at import time.
- Frontend on Vite 8 and React Router 7 (all 6.x releases have unpatched high-severity advisories), with
  lazy routes, shared vocabularies from `/api/meta`, error states and API error messages in toasts.

### Fixed

- The event budget is no longer copied into an "[Auto] Budget" cost: it was double-counted in the estimates
  and duplicated when the event was renamed.
- Accepting a bid creates exactly one cost, linked to the bid; leaving Accepted or deleting the bid removes
  it, and a paid cost is protected (409).
- Deleting a vendor no longer removes paid costs from an event's books: it is refused (409) while any of
  the vendor's costs is paid.
- N+1 queries in the bid, cost and vendor-comparison endpoints; every operation is one transaction.

### Added

- `/health` with a database check, `/api/meta`, `/api/analytics/budget`, pagination with `X-Total-Count`,
  JSON logs with request ids, and opt-in OpenTelemetry export to Azure Monitor.
- Tests: 80 backend (pytest) and 25 frontend (Vitest, Testing Library).
- Docker images, a Compose stack on SQL Server 2022 with a SQLite `lite` profile, demo seed data, CI with an
  end-to-end smoke test on both databases, and Dependabot.

### Removed

- Hard-coded database credential defaults and `setup_db.sql`.

[1.0.0]: https://github.com/Audacity01/indian-banquet-tracker/releases/tag/v1.0.0
