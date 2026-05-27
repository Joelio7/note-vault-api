from __future__ import annotations

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from models.note import Note


async def create_test_note(
    session: AsyncSession,
    content: str | None = None,
    title: str | None = None,
) -> Note:
    note = Note(
        content=content or f"Test note content {uuid.uuid4().hex[:6]}",
        title=title or f"Test note title {uuid.uuid4().hex[:6]}",
    )
    session.add(note)
    await session.flush()
    return note
