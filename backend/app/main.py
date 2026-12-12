"""Application factory. Run with: uvicorn app.main:create_app --factory

The schema is managed by Alembic (python -m app.bootstrap), never created at startup.
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app import __version__
from app.api.routers import analytics, bids, costs, events, vendors
from app.core.config import Settings, get_settings
from app.db.session import create_db_engine, create_session_factory
from app.services.errors import DomainError


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    engine = create_db_engine(settings.sqlalchemy_url)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        yield
        engine.dispose()

    app = FastAPI(
        title="Indian Banquet Tracker API",
        description="Events, vendors, bids, costs and budget analytics for Indian banquets.",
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
    )

    @app.exception_handler(DomainError)
    async def domain_error(_request: Request, exc: DomainError) -> JSONResponse:
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

    for module in (vendors, events, bids, costs, analytics):
        app.include_router(module.router)

    @app.get("/", include_in_schema=False)
    def root() -> dict[str, str]:
        return {"name": app.title, "version": __version__, "docs": "/docs"}

    return app
