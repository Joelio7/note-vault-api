from __future__ import annotations

from pydantic import BaseModel, Field, field_validator


class CreateNoteRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=10000)
    title: str = Field(..., min_length=1, max_length=255)

    @field_validator("content", "title", mode="before")
    @classmethod
    def reject_blank(cls, v: str) -> str:
        if isinstance(v, str) and not v.strip():
            raise ValueError("must not be blank")
        return v
