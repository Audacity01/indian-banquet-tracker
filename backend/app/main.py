"""Application factory. Run with: uvicorn app.main:create_app --factory

The schema is managed by Alembic (python -m app.bootstrap), never created at startup.
"""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, OperationalError

from app import __version__
from app.api.middleware import REQUEST_ID_HEADER, RequestContextMiddleware
from app.api.routers import analytics, bids, costs, events, health, meta, vendors
from app.core.config import Settings, get_settings
from app.core.logging import configure_logging
from app.core.telemetry import configure_telemetry
from app.db.session import create_db_engine, create_session_factory
from app.services.errors import DomainError

logger = logging.getLogger("app")


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    configure_logging(settings.log_level, settings.log_format)
    engine = create_db_engine(settings.sqlalchemy_url)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        logger.info(
            "starting",
            extra={
                "version": __version__,
                "database": engine.dialect.name,
                "telemetry": app.state.telemetry,
            },
        )
        yield
        engine.dispose()

    app = FastAPI(
        title="Indian Banquet Tracker API",
        description=(
            "Events, vendors, bids, costs and budget analytics for Indian banquets. "
            "A local demo: there is no authentication."
        ),
        version=__version__,
        lifespan=lifespan,
    )
    app.state.settings = settings
    app.state.engine = engine
    app.state.session_factory = create_session_factory(engine)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Total-Count", REQUEST_ID_HEADER],
    )
    # Added last, so it is the outermost: it sees every request, including failed ones.
    app.add_middleware(RequestContextMiddleware)
    app.state.telemetry = configure_telemetry(app, engine, settings)

    @app.exception_handler(DomainError)
    async def domain_error(_request: Request, exc: DomainError) -> JSONResponse:
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

    @app.exception_handler(IntegrityError)
    async def integrity_error(_request: Request, exc: IntegrityError) -> JSONResponse:
        logger.warning("integrity error: %s", exc.orig)
        return JSONResponse(
            status_code=409, content={"detail": "The change conflicts with existing data."}
        )

    @app.exception_handler(OperationalError)
    async def database_unavailable(_request: Request, exc: OperationalError) -> JSONResponse:
        logger.error("database error: %s", exc.orig)
        return JSONResponse(status_code=503, content={"detail": "The database is unavailable."})

    for module in (health, meta, vendors, events, bids, costs, analytics):
        app.include_router(module.router)

    @app.get("/", include_in_schema=False)
    def root() -> dict[str, str]:
        return {"name": app.title, "version": __version__, "docs": "/docs", "health": "/health"}

    return app
