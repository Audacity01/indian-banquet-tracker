# Indian Banquet Tracker

[![CI](https://github.com/Audacity01/indian-banquet-tracker/actions/workflows/ci.yml/badge.svg)](https://github.com/Audacity01/indian-banquet-tracker/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Python 3.12](https://img.shields.io/badge/python-3.12-3776AB?logo=python&logoColor=white)
![Node 24](https://img.shields.io/badge/node-24-5FA04E?logo=node.js&logoColor=white)

Plan Indian banquet events (weddings, receptions, engagements) and keep the money straight: collect vendor
bids, accept the right ones, track estimated against actual cost, and see each event's budget at a glance.
FastAPI, SQLAlchemy and SQL Server behind a React dashboard.

> **v1.0.** A personal full-stack project, started in March 2026 and hardened in December 2026: exact money
> types, real enums, Alembic migrations, a service layer with tested business rules, Docker, and CI that runs
> the whole stack against SQL Server 2022. **No authentication: it is a local demo** (see
> [Limitations](#limitations-and-roadmap)).

## What it does

![Dashboard: event, vendor and bid counts, budget against cost per event, and cost by category](docs/images/dashboard.webp)

- **Events**: weddings, engagements, receptions and more, each with a date, venue, guest count and budget.
- **Vendors**: caterers, decorators, venues, photographers and the rest, with contacts and a 0-5 rating.
- **Bids**: vendors bid per event; a bid moves Pending -> Negotiating -> Accepted, or is Rejected.
  Accepting one turns it into a cost automatically.
- **Costs**: estimated and actual amounts, paid or unpaid, from accepted bids or entered by hand.
- **Analytics**: budget against estimated and actual cost per event, cost by category, bid ranges per
  category, and each vendor's average bid and acceptance rate.

| Bids | Costs | Price analysis |
| --- | --- | --- |
| ![Bids table with the status flow and accept/reject actions](docs/images/bids.webp) | ![Costs table with totals, variance and paid/unpaid split](docs/images/costs.webp) | ![Bid ranges and averages by category, vendor comparison](docs/images/price-analysis.webp) |

The screenshots show the demo data the stack seeds on first start (every name in it is made up).

## Quick start

Needs Docker. SQL Server 2022, then migrations and demo data, then the API, then the web app:

```bash
cp .env.example .env               # then set MSSQL_SA_PASSWORD to a strong password of your own
docker compose up --build --wait   # returns once every service is healthy (a few minutes the first time)
```

Open <http://localhost:3000>. The API's Swagger UI is at <http://localhost:8000/docs> and its health check at
<http://localhost:8000/health>. Stop with `docker compose down` (add `--volumes` to delete the data).

No SQL Server (an ARM laptop, or little memory)? The `lite` profile runs the same images on SQLite and needs
no `.env`: `docker compose --profile lite up --build --wait web-lite`, then open <http://localhost:3001>.

<details>
<summary>Run it without Docker</summary>

Needs Python 3.12 with [uv](https://docs.astral.sh/uv/), and Node 24. With no database configured, the API uses
a local SQLite file.

```bash
# terminal 1: the API on :8000
cd backend
uv sync
uv run python -m app.bootstrap --seed      # apply the migrations, add the demo data
uv run uvicorn app.main:create_app --factory --reload

# terminal 2: the web app on :3000 (proxies /api to :8000)
cd frontend
npm ci
npm run dev
```

To use SQL Server instead, set the `DB_*` variables in `backend/.env` (see [Configuration](#configuration))
and add `--create-database` to the bootstrap command.
</details>

## Usage

The UI covers everything; the API is plain JSON and documented at `/docs`. Accepting a bid creates its cost:

```console
$ curl -s -X PUT localhost:8000/api/bids/14 -H 'Content-Type: application/json' -d '{"status": "Accepted"}'
{"id": 14, "event_id": 3, "vendor_id": 6, "bid_amount": 450000.0, "status": "Accepted",
 "vendor_name": "Sagar Lawns", "event_name": "Kapoor Reception", ...}

$ curl -s 'localhost:8000/api/costs/?event_id=3'
[{"id": 14, "event_id": 3, "vendor_id": 6, "bid_id": 14, "category": "Venue",
  "description": "Accepted bid from Sagar Lawns", "estimated_amount": 450000.0, "actual_amount": 450000.0,
  "is_paid": false, "payment_date": null, ...}]

$ curl -s 'localhost:8000/api/analytics/budget?event_id=3'
[{"event_id": 3, "event_name": "Kapoor Reception", "budget": 1200000.0, "estimated_cost": 450000.0,
  "actual_cost": 450000.0, "remaining": 750000.0, "utilization": 37.5}]
```

A paid cost is never changed behind your back, and invalid input never reaches the database:

```console
$ curl -s -X PUT localhost:8000/api/bids/3 -H 'Content-Type: application/json' -d '{"status": "Rejected"}'
{"detail": "The cost created by this bid is already paid; mark it unpaid before you move the bid out of Accepted."}   # 409

$ curl -s -X POST localhost:8000/api/bids/ -H 'Content-Type: application/json' -d '{"event_id": 3, "vendor_id": 6, "bid_amount": 0}'
{"detail": [{"type": "greater_than", "loc": ["body", "bid_amount"], "msg": "Input should be greater than 0", ...}]}   # 422
```

| Resource | Endpoints |
| --- | --- |
| Events, vendors, bids, costs | `GET` (list, with filters and `limit`/`offset`; total in `X-Total-Count`), `POST`, `GET/PUT/DELETE /{id}` under `/api/events/`, `/api/vendors/`, `/api/bids/`, `/api/costs/` |
| Analytics | `/api/analytics/dashboard`, `/budget`, `/cost-breakdown`, `/price-analysis`, `/vendor-comparison`, `/recent-activity` |
| Metadata | `/api/meta`: categories, event types and statuses (the frontend builds its dropdowns from it) |
| Health | `/health`: 200 when the database answers, 503 when it does not |

### Business rules

1. **The budget lives on the event.** It is compared with the event's costs in analytics, never stored as a
   cost row.
2. **One accepted bid, one cost.** Accepting a bid creates a cost (vendor's category, bid amount) owned by
   that bid. Changing the accepted amount updates it; moving the bid out of Accepted, or deleting the bid,
   removes it.
3. **Paid means settled.** A paid cost is never changed or removed through its bid or its vendor (409). A
   bid's cost cannot be deleted or moved to another vendor directly; change the bid instead.
4. **A paid cost has a payment date** (today if none is given); marking it unpaid clears the date.
5. **Deleting an event deletes its bids and costs; deleting a vendor deletes its bids and unpaid costs**, in
   the same transaction. A vendor with a paid cost is kept (409): money already paid stays on the books.
6. **Every request is one transaction**: a rejected request changes nothing.

## Architecture

```mermaid
flowchart LR
    browser([Browser]) -->|":3000"| web["web: nginx<br/>React SPA + /api proxy"]
    web -->|"/api, /health"| api["api: FastAPI<br/>routers -> services -> SQLAlchemy"]
    migrate["migrate (one-shot)<br/>create DB, Alembic upgrade, seed"] --> db
    api --> db[("SQL Server 2022<br/>or SQLite (lite profile)")]
    api -.->|"only if APPLICATIONINSIGHTS_CONNECTION_STRING is set"| appinsights["Azure Monitor<br/>Application Insights"]
```

- **backend/**: `app/api` (thin routers, request-id and logging middleware), `app/services` (every business
  rule, one transaction per operation), `app/models` and `app/schemas` (SQLAlchemy and Pydantic),
  `app/core` (settings, JSON logging, telemetry), `migrations/` (Alembic), `tests/`.
- **frontend/**: React 18 and React Router with one lazily loaded chunk per page, Recharts, a small
  `useApiData` hook for loading state, and vocabularies served by `/api/meta`.

```mermaid
erDiagram
    EVENT ||--o{ BID : receives
    VENDOR ||--o{ BID : submits
    EVENT ||--o{ COST : incurs
    VENDOR |o--o{ COST : "is paid through"
    BID |o--o| COST : "creates when accepted"
    EVENT {
        int id PK
        nvarchar name
        varchar event_type "Wedding, Engagement, ..."
        datetime event_date
        numeric budget "12,2"
        varchar status "Planning ... Cancelled"
    }
    VENDOR {
        int id PK
        nvarchar name
        varchar category "Catering, Venue, ..."
        float rating "0-5"
    }
    BID {
        int id PK
        int event_id FK
        int vendor_id FK
        numeric bid_amount "12,2, > 0"
        varchar status "Pending, Negotiating, Accepted, Rejected"
    }
    COST {
        int id PK
        int event_id FK
        int vendor_id FK "nullable"
        int bid_id FK "nullable, unique when set"
        varchar category
        numeric estimated_amount "12,2"
        numeric actual_amount "12,2"
        bit is_paid
        datetime payment_date
    }
```

## Design decisions

- **The budget is not a cost.** The first version copied each event's budget into an "[Auto] Budget" cost
  row so it showed on the Costs page. That counted the budget twice in the estimates, and renaming the event
  created a second row. Keeping the budget on the event and comparing it in analytics removed both bugs and
  made the numbers honest.
- **A bid owns its cost.** `costs.bid_id` replaced matching costs to bids by event and vendor, which merged
  two accepted bids from one vendor and left a cost behind when a bid was rejected. Refusing to touch a paid
  cost (409) is deliberate: money already paid should never change as a side effect.
- **Exact money, JSON numbers.** Amounts are `NUMERIC(12,2)` in the database and `Decimal` in Python, but
  still plain numbers in the API, so the frontend did not have to change how it reads them.
- **One migration for two databases.** SQL Server is the real target and SQLite keeps tests fast and the lite
  profile light. The migration is written for both: no `ON DELETE CASCADE` (SQL Server rejects the multiple
  cascade paths, so the ORM deletes children in one transaction) and a filtered unique index on
  `costs.bid_id` (a SQL Server `UNIQUE` constraint would allow only one manual cost). CI runs the same smoke
  test on both.
- **Kept Python.** It is a .NET-heavy portfolio, but the value here is in the business rules, not the
  framework; a port would have been churn. Telemetry is opt-in OpenTelemetry rather than a cloud SDK baked
  into the code.

## Testing and quality

```bash
(cd backend  && uv sync --locked && uv run pytest --cov)   # 81 tests: API, rules, migrations, telemetry
(cd frontend && npm ci && npm test)                        # 27 tests: bid and cost pages, helpers
```

CI ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)) runs on every push to `main` and every pull request:

| Job | Checks |
| --- | --- |
| backend | `ruff check`, `ruff format --check`, strict `mypy`, pytest with branch coverage (at least 80% on `app/services`), `pip-audit` on the runtime dependencies |
| frontend | ESLint, Prettier, Vitest with coverage, `vite build`, `npm audit --omit=dev --audit-level=high` |
| docker | builds the images, starts SQL Server -> migrate/seed -> API -> web, waits for health, runs [`backend/scripts/smoke_test.py`](backend/scripts/smoke_test.py) end to end through nginx; then the same on the SQLite profile |
| repository | no build output or `node_modules` tracked |

Coverage is reported in each job's summary. Dependabot keeps uv, npm, Docker and Actions dependencies current.

## Configuration

The API reads environment variables (or a git-ignored `backend/.env`; see
[`backend/.env.example`](backend/.env.example)). Nothing has a credential default.

| Variable | Default | Purpose |
| --- | --- | --- |
| `DATABASE_URL` | - | Full SQLAlchemy URL; overrides the `DB_*` settings. Without it or `DB_SERVER`, a local SQLite file `./banquet.db` |
| `DB_SERVER`, `DB_PORT`, `DB_NAME` | -, 1433, `IndianBanquetTracker` | SQL Server location |
| `DB_DRIVER` | `ODBC Driver 18 for SQL Server` | The ODBC driver name (the Docker image installs this one) |
| `DB_USERNAME`, `DB_PASSWORD` | - | SQL login; required with `DB_SERVER` unless `DB_AUTHENTICATION` is set |
| `DB_AUTHENTICATION` | - | Entra ID auth through ODBC Driver 18, e.g. `ActiveDirectoryMsi` for a managed identity (no password) |
| `DB_ENCRYPT`, `DB_TRUST_SERVER_CERTIFICATE` | `true`, `false` | TLS to SQL Server; trust a self-signed certificate only for a local container |
| `CORS_ORIGINS` | `http://localhost:3000,http://localhost:5173` | Browser origins allowed to call the API directly |
| `LOG_LEVEL`, `LOG_FORMAT` | `INFO`, `json` | One JSON object per line, or `text` |
| `APPLICATIONINSIGHTS_CONNECTION_STRING` | - | Export traces (requests and SQL) and the app's logs to Application Insights |
| `OTEL_CONSOLE_EXPORTER`, `OTEL_SERVICE_NAME` | `false`, `banquet-tracker-api` | Print spans to stdout instead; the service name on every span |

Docker Compose reads `MSSQL_SA_PASSWORD` (and optionally `APPLICATIONINSIGHTS_CONNECTION_STRING`) from the
root [`.env.example`](.env.example) copy. The frontend takes `VITE_API_URL` at build time (default `/api`).

### Azure

Nothing here is deployed, and the repo contains no infrastructure. What is in place, and tested:

- **Telemetry**: set `APPLICATIONINSIGHTS_CONNECTION_STRING` and the `azure-monitor-opentelemetry` distro
  exports request and SQL spans and the app's logs; unset, nothing is configured
  ([`app/core/telemetry.py`](backend/app/core/telemetry.py), covered by `tests/test_telemetry.py`).
- **Managed identity for Azure SQL**: `DB_AUTHENTICATION=ActiveDirectoryMsi` (plus `DB_USERNAME` set to the
  client id for a user-assigned identity) makes ODBC Driver 18 fetch the token; no password is stored.
  Covered by a settings test, not exercised against Azure.
- **Container-ready**: the images take all configuration from environment variables, run as non-root and
  expose `/health` for a platform probe.

## Limitations and roadmap

- **No authentication or authorization.** Anyone who can reach the API can change everything. Compose binds
  every port to 127.0.0.1; do not expose it. Entra ID sign-in would be the first step before any hosting.
- One currency (INR) and local, time-zone-naive dates.
- The UI loads the first 100 rows of each list (it says so when there are more); the API pages with
  `limit`/`offset`, but the UI has no pager yet.
- No optimistic concurrency: the last write wins.
- SQLAlchemy stays on 2.0.x until `opentelemetry-instrumentation-sqlalchemy` supports 2.1 (a test fails if
  SQL spans stop appearing).
- Databases created by versions before 1.0 (tables made by `create_all`) are not migrated; start a new one.
- Next: a pager in the UI, and a Playwright end-to-end test in CI.

## License and credits

[MIT](LICENSE) © 2026 Vaibhav Joshi. Built with [FastAPI](https://fastapi.tiangolo.com/),
[SQLAlchemy](https://www.sqlalchemy.org/), [Alembic](https://alembic.sqlalchemy.org/),
[React](https://react.dev/), [Recharts](https://recharts.org/) and [Vite](https://vite.dev/); the
[Inter](https://rsms.me/inter/) font is served by Google Fonts (SIL Open Font License). See
[CONTRIBUTING.md](CONTRIBUTING.md) to work on it and [SECURITY.md](SECURITY.md) to report a vulnerability.
