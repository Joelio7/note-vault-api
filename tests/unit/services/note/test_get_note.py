from __future__ import annotations

import uuid

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from error.exceptions.not_found import NotFound
from services.note.services import get_note
from tests.common.repository import create_test_note


class TestGetNote:
    async def test_returns_existing_note(self, db_session: AsyncSession) -> None:
        created = await create_test_note(session=db_session, content="Fetchable")
        fetched = await get_note(note_id=created.id, session=db_session)
        assert fetched.id == created.id
        assert fetched.content == "Fetchable"

    async def test_unknown_id_raises_not_found(self, db_session: AsyncSession) -> None:
        with pytest.raises(NotFound):
            await get_note(note_id=uuid.uuid4(), session=db_session)
