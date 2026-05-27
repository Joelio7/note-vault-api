from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db import get_one_or_throw
from models.note import Note

from .types import CreateNoteArgs


async def create_note(args: CreateNoteArgs, session: AsyncSession) -> Note:
    """Creates and persists a new note in the vault."""
    note = Note(
        content=args.content,
        title=args.title,
    )
    session.add(note)
    await session.flush()
    return note


async def get_note(note_id: UUID, session: AsyncSession) -> Note:
    """Returns a note by ID. Raises NotFound if it does not exist."""
    return await get_one_or_throw(
        session=session,
        model=Note,
        id=note_id,
    )


async def list_notes(session: AsyncSession) -> list[Note]:
    """Returns all notes in the vault, ordered newest first."""
    result: list[Note] = []
    query_result = await session.execute(select(Note).order_by(Note.created_at.desc()))
    result = list(query_result.scalars().all())
    return result


async def delete_note(note_id: UUID, session: AsyncSession) -> None:
    """Deletes a note by ID. Raises NotFound if it does not exist."""
    note: Note = await get_one_or_throw(
        session=session,
        model=Note,
        id=note_id,
    )
    await session.delete(note)
    await session.flush()
