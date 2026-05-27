from __future__ import annotations

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from models.user import User
from services.note.services import create_note
from services.note.types import CreateNoteArgs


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
        self,
        content: str,
        title: str,
        db_session: AsyncSession,
        test_user: User,
    ) -> None:
        note = await create_note(
            args=CreateNoteArgs(
                content=content,
                title=title,
                user=test_user,
            ),
            session=db_session,
        )
        assert note.id is not None
        assert note.content == content
        assert note.title == title
