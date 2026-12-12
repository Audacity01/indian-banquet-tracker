"""Application settings, read from environment variables (and an optional, git-ignored `.env` file).

Nothing here has a credential default. The database is chosen in this order:

1. `DATABASE_URL`, a full SQLAlchemy URL (tests and the Docker "lite" profile use SQLite this way);
2. `DB_SERVER` and friends, which build a SQL Server URL for the Microsoft ODBC driver;
3. otherwise a local SQLite file, `./banquet.db`, so the API starts with no setup at all.
"""

from __future__ import annotations

import re
from functools import lru_cache
from typing import Annotated, Literal

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict
from sqlalchemy.engine import URL, make_url

SQLITE_FALLBACK_URL = "sqlite:///./banquet.db"
_DB_NAME = re.compile(r"^[A-Za-z0-9_]{1,128}$")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str | None = None

    db_server: str | None = None
    db_port: int | None = Field(default=None, ge=1, le=65535)
    db_name: str = "IndianBanquetTracker"
    db_username: str | None = None
    db_password: SecretStr | None = None
    db_driver: str = "ODBC Driver 18 for SQL Server"
    db_encrypt: bool = True
    db_trust_server_certificate: bool = False
    # Entra ID authentication for ODBC 18: ActiveDirectoryMsi (managed identity) and friends.
    db_authentication: str | None = None

    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    log_format: Literal["json", "text"] = "json"

    # Telemetry is off unless one of these is set (see app/core/telemetry.py).
    applicationinsights_connection_string: SecretStr | None = None
    otel_console_exporter: bool = False
    otel_service_name: str = "banquet-tracker-api"

    cors_origins: Annotated[list[str], NoDecode] = [
        "http://localhost:3000",
        "http://localhost:5173",
    ]

    @field_validator("cors_origins", mode="before")
    @classmethod
    def _split_origins(cls, value: object) -> object:
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value

    @field_validator("log_level", mode="before")
    @classmethod
    def _upper_level(cls, value: object) -> object:
        return value.upper() if isinstance(value, str) else value

    @model_validator(mode="after")
    def _check_database(self) -> Settings:
        if self.database_url or not self.db_server:
            return self
        if not _DB_NAME.match(self.db_name):
            raise ValueError("DB_NAME may contain only letters, digits and underscores")
        if not self.db_authentication and (not self.db_username or not self.db_password):
            raise ValueError(
                "DB_USERNAME and DB_PASSWORD are required when DB_SERVER is set "
                "(or set DB_AUTHENTICATION, e.g. ActiveDirectoryMsi, for Entra ID authentication)"
            )
        return self

    @property
    def sqlalchemy_url(self) -> URL:
        if self.database_url:
            return make_url(self.database_url)
        if self.db_server:
            return self.mssql_url(self.db_name)
        return make_url(SQLITE_FALLBACK_URL)

    def mssql_url(self, database: str) -> URL:
        """A `mssql+pyodbc` URL for `database` on `DB_SERVER` (the bootstrap also uses `master`)."""
        query = {
            "driver": self.db_driver,
            "Encrypt": "yes" if self.db_encrypt else "no",
            "TrustServerCertificate": "yes" if self.db_trust_server_certificate else "no",
        }
        if self.db_authentication:
            query["Authentication"] = self.db_authentication
        password = None
        if self.db_password and not self.db_authentication:
            password = self.db_password.get_secret_value()
        return URL.create(
            "mssql+pyodbc",
            username=self.db_username,
            password=password,
            host=self.db_server,
            port=self.db_port,
            database=database,
            query=query,
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()
