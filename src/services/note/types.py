from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CreateNoteArgs:
    """Arguments for creating a note."""

    content: str
    title: str | None = None
