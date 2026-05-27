from __future__ import annotations

import uuid

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from error.exceptions.not_found import NotFound
from models.user import User
from services.note.services import get_note
from tests.common.repository import create_test_note


class TestGetNote:
    async def test_returns_existing_note(
        self, db_session: AsyncSession, test_user: User
    ) -> None:
        created = await create_test_note(
            session=db_session, user=test_user, content="Fetchable"
        )
        fetched = await get_note(note_id=created.id, user=test_user, session=db_session)
        assert fetched.id == created.id
        assert fetched.content == "Fetchable"

    async def test_unknown_id_raises_not_found(
        self, db_session: AsyncSession, test_user: User
    ) -> None:
        with pytest.raises(NotFound):
            await get_note(note_id=uuid.uuid4(), user=test_user, session=db_session)
