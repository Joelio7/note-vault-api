from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from dependencies.auth import get_current_user
from dependencies.database import get_session
from models.user import User
from schemas.note.requests import CreateNoteRequest, UpdateNoteRequest
from schemas.note.responses import NoteListResponse, NoteResponse
from services.note.services import (
    create_note,
    delete_note,
    get_note,
    list_notes,
    update_note,
)
from services.note.types import CreateNoteArgs, UpdateNoteArgs

router = APIRouter()


@router.get("/", response_model=NoteListResponse)
async def list_notes_route(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> NoteListResponse:
    """List all notes belonging to the authenticated user."""
    notes = await list_notes(user=current_user, session=session)
    return NoteListResponse(
        notes=[NoteResponse.model_validate(note) for note in notes],
        total=len(notes),
    )


@router.post("/", response_model=NoteResponse, status_code=status.HTTP_201_CREATED)
async def create_note_route(
    body: CreateNoteRequest,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> NoteResponse:
    """Create a new note for the authenticated user."""
    note = await create_note(
        args=CreateNoteArgs(
            user=current_user,
            content=body.content,
            title=body.title,
        ),
        session=session,
    )
    return NoteResponse.model_validate(note)


@router.get("/{note_id}", response_model=NoteResponse)
async def get_note_route(
    note_id: UUID,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> NoteResponse:
    """Get a single note by ID. Returns 403 if the note belongs to another user."""
    note = await get_note(
        note_id=note_id,
        user=current_user,
        session=session,
    )
    return NoteResponse.model_validate(note)


@router.patch("/{note_id}", response_model=NoteResponse)
async def update_note_route(
    note_id: UUID,
    body: UpdateNoteRequest,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> NoteResponse:
    """
    Partially update a note's content and/or title.

    At least one field must be provided. Each successful update increments
    the note's version counter.
    """
    note = await update_note(
        args=UpdateNoteArgs(
            note_id=note_id,
            user=current_user,
            content=body.content,
            title=body.title,
        ),
        session=session,
    )
    return NoteResponse.model_validate(note)


@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_note_route(
    note_id: UUID,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> None:
    """Delete a note. Returns 403 if the note belongs to another user."""
    await delete_note(
        note_id=note_id,
        user=current_user,
        session=session,
    )
