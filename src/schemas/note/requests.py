from __future__ import annotations

from pydantic import BaseModel, Field, field_validator, model_validator


class CreateNoteRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=10000)
    title: str = Field(..., min_length=1, max_length=255)

    @field_validator("content", "title", mode="before")
    @classmethod
    def reject_blank(cls, v: str) -> str:
        if isinstance(v, str) and not v.strip():
            raise ValueError("must not be blank")
        return v


class UpdateNoteRequest(BaseModel):
    content: str | None = Field(default=None, min_length=1, max_length=10000)
    title: str | None = Field(default=None, min_length=1, max_length=255)

    @field_validator("content", "title", mode="before")
    @classmethod
    def reject_blank(cls, v: str | None) -> str | None:
        if isinstance(v, str) and not v.strip():
            raise ValueError("must not be blank")
        return v

    @model_validator(mode="after")
    def at_least_one_field(self) -> UpdateNoteRequest:
        if self.content is None and self.title is None:
            raise ValueError("At least one field must be provided to update")
        return self
