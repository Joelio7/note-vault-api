from __future__ import annotations

from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from models.user import User
from tests.common.repository import create_test_note


class TestDeleteNote:
    async def test_returns_204(
        self, client: AsyncClient, db_session: AsyncSession, test_user: User
    ) -> None:
        note = await create_test_note(session=db_session, user=test_user)
        response = await client.delete(f"/notes/{note.id}")
        assert response.status_code == 204

    async def test_unknown_id_returns_404(self, client: AsyncClient) -> None:
        response = await client.delete("/notes/00000000-0000-0000-0000-000000000000")
        assert response.status_code == 404

    async def test_deleted_note_returns_404_on_fetch(
        self, client: AsyncClient, db_session: AsyncSession, test_user: User
    ) -> None:
        note = await create_test_note(session=db_session, user=test_user)
        await client.delete(f"/notes/{note.id}")
        response = await client.get(f"/notes/{note.id}")
        assert response.status_code == 404
