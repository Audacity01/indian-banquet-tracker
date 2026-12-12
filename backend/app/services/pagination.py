from dataclasses import dataclass
from typing import Any

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session


@dataclass(frozen=True)
class Page:
    limit: int = 100
    offset: int = 0


def paginate[T](db: Session, query: Select[tuple[T]], page: Page) -> tuple[list[T], int]:
    """One page of `query` (which must be ordered, for SQL Server's OFFSET/FETCH) and the total."""
    count_query: Select[Any] = select(func.count()).select_from(query.order_by(None).subquery())
    total = db.scalar(count_query) or 0
    items = list(db.scalars(query.limit(page.limit).offset(page.offset)))
    return items, total
