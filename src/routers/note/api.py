from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from dependencies.database import get_session
from schemas.note.requests import CreateNoteRequest
from schemas.note.responses import NoteListResponse, NoteResponse
from services.note.services import create_note, delete_note, get_note, list_notes
from services.note.types import CreateNoteArgs

router = APIRouter()


@router.get("/", response_model=NoteListResponse)
async def list_notes_route(
    session: AsyncSession = Depends(get_session),
) -> NoteListResponse:
    """List all notes in the vault."""
    notes = await list_notes(session=session)
    return NoteListResponse(
        notes=[NoteResponse.model_validate(note) for note in notes],
        total=len(notes),
    )


@router.post("/", response_model=NoteResponse, status_code=status.HTTP_201_CREATED)
async def create_note_route(
    body: CreateNoteRequest,
    session: AsyncSession = Depends(get_session),
) -> NoteResponse:
    """Create a new note."""
    note = await create_note(
        args=CreateNoteArgs(
            content=body.content,
            title=body.title,
        ),
        session=session,
    )
    return NoteResponse.model_validate(note)


@router.get("/{note_id}", response_model=NoteResponse)
async def get_note_route(
    note_id: UUID,
    session: AsyncSession = Depends(get_session),
) -> NoteResponse:
    """Get a single note by ID."""
    note = await get_note(note_id=note_id, session=session)
    return NoteResponse.model_validate(note)


@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_note_route(
    note_id: UUID,
    session: AsyncSession = Depends(get_session),
) -> None:
    """Delete a note by ID."""
    await delete_note(note_id=note_id, session=session)
