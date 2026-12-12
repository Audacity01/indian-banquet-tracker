import logging
from typing import Literal

from fastapi import APIRouter, Request, Response
from pydantic import BaseModel
from sqlalchemy import Engine, text
from sqlalchemy.exc import SQLAlchemyError

from app import __version__

router = APIRouter(tags=["Health"])
logger = logging.getLogger("app.health")


class HealthResponse(BaseModel):
    status: Literal["ok", "unavailable"]
    database: Literal["ok", "unavailable"]
    version: str


@router.get(
    "/health",
    response_model=HealthResponse,
    responses={503: {"model": HealthResponse, "description": "The database is unreachable"}},
)
def health(request: Request, response: Response) -> HealthResponse:
    """Liveness and readiness in one: 200 when the API can reach its database, 503 otherwise."""
    engine: Engine = request.app.state.engine
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError:
        logger.warning("health check: database unreachable", exc_info=True)
        response.status_code = 503
        return HealthResponse(status="unavailable", database="unavailable", version=__version__)
    return HealthResponse(status="ok", database="ok", version=__version__)
