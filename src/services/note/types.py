from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID
from models.user import User


@dataclass(frozen=True)
class CreateNoteArgs:
    """Arguments for creating a note."""

    content: str
    title: str
    user: User


@dataclass(frozen=True)
class UpdateNoteArgs:
    """Arguments for updating a note."""

    note_id: UUID
    user: User
    content: str | None = None
    title: str | None = None
