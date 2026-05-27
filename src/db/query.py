from __future__ import annotations

from typing import Type, TypeVar

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from error.exceptions.not_found import NotFound

T = TypeVar("T")


async def get_one_or_throw(session: AsyncSession, model: Type[T], **filters) -> T:
    """Fetches a single record by filters. Raises NotFound if it does not exist."""
    result = await session.execute(select(model).filter_by(**filters))
    instance = result.scalar_one_or_none()
    if instance is None:
        raise NotFound(f"{model.__name__} not found")
    return instance


async def get_one_or_none(session: AsyncSession, model: Type[T], **filters) -> T | None:
    """Fetches a single record by filters. Returns None if it does not exist."""
    result = await session.execute(select(model).filter_by(**filters))
    return result.scalar_one_or_none()
