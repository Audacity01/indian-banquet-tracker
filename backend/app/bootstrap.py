"""Prepare the database: optionally create it, then apply every Alembic migration.

    uv run python -m app.bootstrap                     # migrate the configured database
    uv run python -m app.bootstrap --create-database   # SQL Server: create it first if missing

Docker Compose runs this once before the API starts.
"""

from __future__ import annotations

import argparse
import logging
import time
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.exc import DBAPIError

from app.core.config import Settings, get_settings

logger = logging.getLogger("app.bootstrap")

BACKEND_DIR = Path(__file__).resolve().parent.parent

# QUOTENAME() quotes the name inside SQL Server, so no identifier is ever formatted in Python.
CREATE_DATABASE_SQL = text(
    "IF DB_ID(:name) IS NULL "
    "BEGIN DECLARE @sql nvarchar(400) = N'CREATE DATABASE ' + QUOTENAME(:name); EXEC (@sql); END"
)


def ensure_database(url: URL, attempts: int = 30, delay: float = 2.0) -> None:
    """Create the SQL Server database if it does not exist. SQL Server may still be starting."""
    if url.get_backend_name() != "mssql" or not url.database:
        return
    engine = create_engine(url.set(database="master"), isolation_level="AUTOCOMMIT")
    try:
        for attempt in range(1, attempts + 1):
            try:
                with engine.connect() as connection:
                    connection.execute(CREATE_DATABASE_SQL, {"name": url.database})
                logger.info("database %s is ready", url.database)
                return
            except DBAPIError:
                if attempt == attempts:
                    raise
                logger.warning("SQL Server not reachable yet (attempt %d/%d)", attempt, attempts)
                time.sleep(delay)
    finally:
        engine.dispose()


def alembic_config(url: URL) -> Config:
    config = Config(str(BACKEND_DIR / "alembic.ini"))
    config.set_main_option("script_location", str(BACKEND_DIR / "migrations"))
    config.attributes["sqlalchemy_url"] = url
    config.attributes["skip_logging_config"] = True
    return config


def migrate(url: URL) -> None:
    command.upgrade(alembic_config(url), "head")
    logger.info("migrations applied")


def run(settings: Settings, *, create_database: bool = False) -> None:
    url = settings.sqlalchemy_url
    if create_database:
        ensure_database(url)
    migrate(url)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m app.bootstrap", description=__doc__)
    parser.add_argument(
        "--create-database",
        action="store_true",
        help="SQL Server only: create the database if it does not exist (needs rights on master)",
    )
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    run(get_settings(), create_database=args.create_database)


if __name__ == "__main__":
    main()
