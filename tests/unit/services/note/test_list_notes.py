from __future__ import annotations

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from models.user import User
from services.note.services import list_notes
from tests.common.repository import create_test_note


class TestListNotes:
    async def test_returns_empty_list_when_no_notes_exist(
        self, db_session: AsyncSession, test_user: User
    ) -> None:
        notes = await list_notes(session=db_session, user=test_user)
        assert len(notes) == 0

    @pytest.mark.parametrize(
        "count",
        [1, 3],
        ids=[
            "single_note",
            "multiple_notes",
        ],
    )
    async def test_returns_all_notes(
        self, count: int, db_session: AsyncSession, test_user: User
    ) -> None:
        for _ in range(count):
            await create_test_note(session=db_session, user=test_user)
        notes = await list_notes(session=db_session, user=test_user)
        assert len(notes) == count

    async def test_ordered_newest_first(
        self, db_session: AsyncSession, test_user: User
    ) -> None:
        first = await create_test_note(
            session=db_session, user=test_user, content="first"
        )
        second = await create_test_note(
            session=db_session, user=test_user, content="second"
        )
        notes = await list_notes(session=db_session, user=test_user)
        assert notes[0].id == second.id
        assert notes[1].id == first.id
