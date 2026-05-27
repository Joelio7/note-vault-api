from __future__ import annotations

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from services.note.services import create_note
from services.note.types import CreateNoteArgs
from tests.common.repository import create_test_note


class TestCreateNote:
    @pytest.mark.parametrize(
        "content, title",
        [
            ("Hello world", "A Title"),
            ("Hello world", "My Title"),
        ],
        ids=[
            "with_default_title",
            "with_custom_title",
        ],
    )
    async def test_creates_note_successfully(
        self, content: str, title: str | None, db_session: AsyncSession
    ) -> None:
        note = await create_note(
            args=CreateNoteArgs(content=content, title=title),
            session=db_session,
        )
        assert note.id is not None
        assert note.content == content
        assert note.title == title
