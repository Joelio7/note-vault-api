from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db import get_one_or_throw
from error.exceptions.forbidden import Forbidden
from models.note import Note
from models.user import User
from utils.utils import utcnow

from .types import CreateNoteArgs, UpdateNoteArgs


async def validate_note_belongs_to_user(
    note_id: UUID,
    user: User,
    session: AsyncSession,
) -> Note:
    """Validates that a note belongs to the given user. Raises Forbidden if not."""
    note: Note = await get_one_or_throw(session=session, model=Note, id=note_id)
    if note.user_id != user.id:
        raise Forbidden("You do not have permission to access this note")
    return note


async def create_note(args: CreateNoteArgs, session: AsyncSession) -> Note:
    """Creates and persists a new note in the vault."""
    note = Note(
        content=args.content,
        title=args.title,
        user_id=args.user.id,
    )
    session.add(note)
    await session.flush()
    return note


async def get_note(note_id: UUID, user: User, session: AsyncSession) -> Note:
    """Returns a note by ID. Raises NotFound if it does not exist."""
    note = await validate_note_belongs_to_user(
        note_id=note_id,
        user=user,
        session=session,
    )
    return note


async def list_notes(session: AsyncSession, user: User) -> list[Note]:
    """Returns all notes in the vault, ordered newest first."""
    result: list[Note] = []
    query_result = await session.execute(
        select(Note).where(Note.user_id == user.id).order_by(Note.created_at.desc())
    )
    result = list(query_result.scalars().all())
    return result


async def update_note(args: UpdateNoteArgs, session: AsyncSession) -> Note:
    """
    Updates a note's content and/or title and increments the version counter.

    Raises Forbidden if the note does not belong to the requesting user.
    """
    note: Note = await get_one_or_throw(session=session, model=Note, id=args.note_id)
    await validate_note_belongs_to_user(
        note_id=args.note_id, user=args.user, session=session
    )

    if args.content is not None:
        note.content = args.content
    if args.title is not None:
        note.title = args.title

    note.version += 1
    note.updated_at = utcnow()

    await session.flush()
    return note


async def delete_note(note_id: UUID, user: User, session: AsyncSession) -> None:
    """Deletes a note by ID. Raises NotFound if it does not exist."""
    await validate_note_belongs_to_user(
        note_id=note_id,
        user=user,
        session=session,
    )
    note: Note = await get_one_or_throw(
        session=session,
        model=Note,
        id=note_id,
    )
    await session.delete(note)
    await session.flush()
