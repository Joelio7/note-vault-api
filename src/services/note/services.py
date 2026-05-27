from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db import get_one_or_throw
from error.exceptions.invalid_input import InvalidInput
from models.note import Note

from .types import CreateNoteArgs


async def validate_content_not_empty(content: str) -> None:
    """Validates that note content is not blank or whitespace-only."""
    if len(content.strip()) == 0:
        raise InvalidInput("Note content cannot be empty")


async def validate_content_length(content: str) -> None:
    """Validates that note content does not exceed the maximum allowed length."""
    if len(content) > 10000:
        raise InvalidInput("Note content cannot exceed 10,000 characters")


async def validate_create_note(args: CreateNoteArgs) -> None:
    """Runs all validation checks before creating a note."""
    await validate_content_not_empty(content=args.content)
    await validate_content_length(content=args.content)


async def create_note(args: CreateNoteArgs, session: AsyncSession) -> Note:
    """Creates and persists a new note in the vault."""
    await validate_create_note(args=args)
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
