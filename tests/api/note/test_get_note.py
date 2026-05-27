from __future__ import annotations

from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from models.user import User
from tests.common.repository import create_test_note


class TestGetNote:
    async def test_returns_200_for_existing_note(
        self, client: AsyncClient, db_session: AsyncSession, test_user: User
    ) -> None:
        note = await create_test_note(session=db_session, user=test_user)
        response = await client.get(f"/notes/{note.id}")
        assert response.status_code == 200

    async def test_returns_correct_note_data(
        self, client: AsyncClient, db_session: AsyncSession, test_user: User
    ) -> None:
        note = await create_test_note(
            session=db_session, user=test_user, content="Specific content"
        )
        response = await client.get(f"/notes/{note.id}")
        data = response.json()
        assert data["content"] == "Specific content"
        assert data["id"] == str(note.id)

    async def test_unknown_id_returns_404(self, client: AsyncClient) -> None:
        response = await client.get("/notes/00000000-0000-0000-0000-000000000000")
        assert response.status_code == 404
