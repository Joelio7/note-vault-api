from __future__ import annotations

import uuid

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from error.exceptions.forbidden import Forbidden
from error.exceptions.not_found import NotFound
from models.user import User
from services.note.services import update_note
from services.note.types import UpdateNoteArgs
from tests.common.repository import create_test_note, create_test_user


class TestUpdateNote:
    async def test_updates_content(
        self, db_session: AsyncSession, test_user: User
    ) -> None:
        note = await create_test_note(session=db_session, user=test_user)
        updated = await update_note(
            args=UpdateNoteArgs(note_id=note.id, user=test_user, content="New content"),
            session=db_session,
        )
        assert updated.content == "New content"
        assert updated.title == note.title

    async def test_updates_title(
        self, db_session: AsyncSession, test_user: User
    ) -> None:
        note = await create_test_note(session=db_session, user=test_user)
        updated = await update_note(
            args=UpdateNoteArgs(note_id=note.id, user=test_user, title="New title"),
            session=db_session,
        )
        assert updated.title == "New title"
        assert updated.content == note.content

    async def test_updates_both_fields(
        self, db_session: AsyncSession, test_user: User
    ) -> None:
        note = await create_test_note(session=db_session, user=test_user)
        updated = await update_note(
            args=UpdateNoteArgs(
                note_id=note.id,
                user=test_user,
                content="Updated content",
                title="Updated title",
            ),
            session=db_session,
        )
        assert updated.content == "Updated content"
        assert updated.title == "Updated title"

    async def test_increments_version(
        self, db_session: AsyncSession, test_user: User
    ) -> None:
        note = await create_test_note(session=db_session, user=test_user)
        original_version = note.version
        updated = await update_note(
            args=UpdateNoteArgs(note_id=note.id, user=test_user, content="v2"),
            session=db_session,
        )
        assert updated.version == original_version + 1

    async def test_unknown_id_raises_not_found(
        self, db_session: AsyncSession, test_user: User
    ) -> None:
        with pytest.raises(NotFound):
            await update_note(
                args=UpdateNoteArgs(note_id=uuid.uuid4(), user=test_user, content="x"),
                session=db_session,
            )

    async def test_other_users_note_raises_forbidden(
        self, db_session: AsyncSession, test_user: User
    ) -> None:
        other_user = await create_test_user(session=db_session)
        note = await create_test_note(session=db_session, user=other_user)
        with pytest.raises(Forbidden):
            await update_note(
                args=UpdateNoteArgs(note_id=note.id, user=test_user, content="hijack"),
                session=db_session,
            )
