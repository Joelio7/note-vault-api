from __future__ import annotations

from pydantic import BaseModel, Field


class CreateNoteRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=10000)
    title: str = Field(..., min_length=1, max_length=255)
