from typing import Any

import pytest
from pydantic import ValidationError

from app.core.config import Settings


def make_settings(**values: Any) -> Settings:
    return Settings(_env_file=None, **values)  # type: ignore[call-arg]


def test_falls_back_to_local_sqlite(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("DATABASE_URL", "DB_SERVER"):
        monkeypatch.delenv(name, raising=False)
    assert make_settings().sqlalchemy_url.render_as_string() == "sqlite:///./banquet.db"


def test_database_url_wins_over_db_server() -> None:
    settings = make_settings(database_url="sqlite://", db_server="sql.example.test")
    assert settings.sqlalchemy_url.get_backend_name() == "sqlite"


def test_builds_sql_server_url_from_parts() -> None:
    settings = make_settings(
        db_server="localhost",
        db_port=1433,
        db_username="app_user",
        db_password="not-a-real-password",
        db_trust_server_certificate=True,
    )
    url = settings.sqlalchemy_url
    assert url.drivername == "mssql+pyodbc"
    assert (url.host, url.port, url.database) == ("localhost", 1433, "IndianBanquetTracker")
    assert url.query["driver"] == "ODBC Driver 18 for SQL Server"
    assert url.query["Encrypt"] == "yes"
    assert url.query["TrustServerCertificate"] == "yes"
    assert url.password == "not-a-real-password"
    assert "not-a-real-password" not in str(url)  # rendered URLs mask the password


def test_managed_identity_needs_no_password() -> None:
    settings = make_settings(
        db_server="banquet.database.windows.net", db_authentication="ActiveDirectoryMsi"
    )
    url = settings.sqlalchemy_url
    assert url.query["Authentication"] == "ActiveDirectoryMsi"
    assert url.password is None


def test_sql_server_without_credentials_is_rejected() -> None:
    with pytest.raises(ValidationError, match="DB_USERNAME and DB_PASSWORD are required"):
        make_settings(db_server="localhost")


def test_database_name_is_restricted() -> None:
    with pytest.raises(ValidationError, match="DB_NAME"):
        make_settings(db_server="localhost", db_name="x]; DROP DATABASE y", db_authentication="x")


def test_cors_origins_accept_a_comma_separated_list(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CORS_ORIGINS", "http://a.test, http://b.test")
    assert make_settings().cors_origins == ["http://a.test", "http://b.test"]
