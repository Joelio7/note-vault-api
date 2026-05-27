from __future__ import annotations

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from models.user import User
from tests.common.repository import create_test_note, create_test_user


class TestUpdateNote:
    async def test_returns_200(
        self, client: AsyncClient, db_session: AsyncSession, test_user: User
    ) -> None:
        note = await create_test_note(session=db_session, user=test_user)
        response = await client.patch(f"/notes/{note.id}", json={"content": "Updated"})
        assert response.status_code == 200

    async def test_updates_content(
        self, client: AsyncClient, db_session: AsyncSession, test_user: User
    ) -> None:
        note = await create_test_note(session=db_session, user=test_user)
        response = await client.patch(
            f"/notes/{note.id}", json={"content": "New content"}
        )
        data = response.json()
        assert data["content"] == "New content"

    async def test_updates_title(
        self, client: AsyncClient, db_session: AsyncSession, test_user: User
    ) -> None:
        note = await create_test_note(session=db_session, user=test_user)
        response = await client.patch(f"/notes/{note.id}", json={"title": "New title"})
        data = response.json()
        assert data["title"] == "New title"

    async def test_increments_version(
        self, client: AsyncClient, db_session: AsyncSession, test_user: User
    ) -> None:
        note = await create_test_note(session=db_session, user=test_user)
        response = await client.patch(f"/notes/{note.id}", json={"content": "v2"})
        data = response.json()
        assert data["version"] == 2

    async def test_unknown_id_returns_404(self, client: AsyncClient) -> None:
        response = await client.patch(
            "/notes/00000000-0000-0000-0000-000000000000",
            json={"content": "x"},
        )
        assert response.status_code == 404

    async def test_other_users_note_returns_403(
        self, client: AsyncClient, db_session: AsyncSession
    ) -> None:
        other_user = await create_test_user(session=db_session)
        note = await create_test_note(session=db_session, user=other_user)
        response = await client.patch(f"/notes/{note.id}", json={"content": "hijack"})
        assert response.status_code == 403

    @pytest.mark.parametrize(
        "body, expected_status",
        [
            ({}, 422),
            ({"content": "   "}, 422),
            ({"title": "   "}, 422),
            ({"content": "x" * 10001}, 422),
            ({"title": "x" * 256}, 422),
        ],
        ids=[
            "no_fields",
            "whitespace_content",
            "whitespace_title",
            "content_too_long",
            "title_too_long",
        ],
    )
    async def test_invalid_inputs_return_422(
        self,
        body: dict,
        expected_status: int,
        client: AsyncClient,
        db_session: AsyncSession,
        test_user: User,
    ) -> None:
        note = await create_test_note(session=db_session, user=test_user)
        response = await client.patch(f"/notes/{note.id}", json=body)
        assert response.status_code == expected_status
