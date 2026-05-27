from __future__ import annotations

import uuid

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from error.exceptions.not_found import NotFound
from services.note.services import delete_note, get_note
from tests.common.repository import create_test_note


class TestDeleteNote:
    async def test_note_not_fetchable_after_delete(
        self, db_session: AsyncSession
    ) -> None:
        note = await create_test_note(session=db_session)
        await delete_note(note_id=note.id, session=db_session)
        with pytest.raises(NotFound):
            await get_note(note_id=note.id, session=db_session)

    async def test_unknown_id_raises_not_found(self, db_session: AsyncSession) -> None:
        with pytest.raises(NotFound):
            await delete_note(note_id=uuid.uuid4(), session=db_session)
