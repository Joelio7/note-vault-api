from __future__ import annotations

from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from models.user import User
from tests.common.repository import create_test_note


class TestListNotes:
    async def test_returns_200(self, client: AsyncClient) -> None:
        response = await client.get("/notes/")
        assert response.status_code == 200

    async def test_returns_empty_list_initially(self, client: AsyncClient) -> None:
        response = await client.get("/notes/")
        data = response.json()
        assert data["notes"] == []
        assert data["total"] == 0

    async def test_returns_all_notes(
        self,
        client: AsyncClient,
        db_session: AsyncSession,
        test_user: User,
    ) -> None:
        await create_test_note(session=db_session, user=test_user)
        await create_test_note(session=db_session, user=test_user)
        response = await client.get("/notes/")
        data = response.json()
        assert data["total"] == 2
        assert len(data["notes"]) == 2
