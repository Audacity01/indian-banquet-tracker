from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, Query, Request, Response
from sqlalchemy.orm import Session, sessionmaker

from app.services.pagination import Page


def get_db(request: Request) -> Iterator[Session]:
    session_factory: sessionmaker[Session] = request.app.state.session_factory
    with session_factory() as session:
        yield session


def get_page(
    limit: Annotated[int, Query(ge=1, le=500, description="Rows to return")] = 100,
    offset: Annotated[int, Query(ge=0, description="Rows to skip")] = 0,
) -> Page:
    return Page(limit=limit, offset=offset)


def set_total_count(response: Response, total: int) -> None:
    """Lists return a plain JSON array; the total row count travels in X-Total-Count."""
    response.headers["X-Total-Count"] = str(total)


DbSession = Annotated[Session, Depends(get_db)]
PageParams = Annotated[Page, Depends(get_page)]
