# Contributing

**Prerequisites:** Python 3.12 with [uv](https://docs.astral.sh/uv/), Node 24 (`frontend/.nvmrc`), Docker for
the full stack.

**Backend** (`cd backend`):

```bash
uv sync                                         # install, including the dev tools
uv run ruff check . && uv run ruff format .     # lint and format
uv run mypy                                     # strict type check
uv run pytest --cov                             # tests with coverage
uv run alembic revision --autogenerate -m "..." # after a model change; review the file, keep it SQL Server-safe
```

**Frontend** (`cd frontend`): `npm ci`, then `npm run lint`, `npm run format`, `npm test`, `npm run build`.

**Everything together:** `docker compose up --build --wait`, then
`python backend/scripts/smoke_test.py http://127.0.0.1:3000`.

**Commits** follow [Conventional Commits](https://www.conventionalcommits.org/) (`feat`, `fix`, `docs`, `test`,
`refactor`, `build`, `ci`, `chore`; `!` for breaking changes). Pull requests are squash-merged.

**Pull request checklist**

- [ ] CI is green (lint, format, types, tests, audits, Docker smoke test)
- [ ] New business rules have tests in `backend/tests/` (and the README's "Business rules" if visible)
- [ ] Schema changes come with an Alembic migration that runs on SQL Server and SQLite
- [ ] No secrets, credentials or real personal data in code, tests or seed data
