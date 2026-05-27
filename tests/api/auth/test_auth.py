from __future__ import annotations

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from services.user.services import register_user
from services.user.types import RegisterUserArgs


class TestRegisterRoute:
    async def test_returns_201(self, client: AsyncClient) -> None:
        response = await client.post(
            "/auth/register",
            json={"email": "new@example.com", "password": "securepass123"},
        )
        assert response.status_code == 201

    async def test_response_has_expected_fields(self, client: AsyncClient) -> None:
        response = await client.post(
            "/auth/register",
            json={"email": "fields@example.com", "password": "securepass123"},
        )
        data = response.json()
        assert data["email"] == "fields@example.com"
        assert "id" in data
        assert "created_at" in data

    async def test_duplicate_email_returns_422(
        self, client: AsyncClient, db_session: AsyncSession
    ) -> None:
        await register_user(
            args=RegisterUserArgs(email="taken@example.com", password="securepass123"),
            session=db_session,
        )
        response = await client.post(
            "/auth/register",
            json={"email": "taken@example.com", "password": "otherpass123"},
        )
        assert response.status_code == 422

    @pytest.mark.parametrize(
        "body, expected_status",
        [
            ({}, 422),
            ({"email": "a@b.com"}, 422),
            ({"password": "securepass123"}, 422),
            ({"email": "a@b.com", "password": "short"}, 422),
            ({"email": "", "password": "securepass123"}, 422),
        ],
        ids=[
            "missing_both",
            "missing_password",
            "missing_email",
            "password_too_short",
            "empty_email",
        ],
    )
    async def test_invalid_inputs_return_422(
        self,
        body: dict,
        expected_status: int,
        client: AsyncClient,
    ) -> None:
        response = await client.post("/auth/register", json=body)
        assert response.status_code == expected_status


class TestLoginRoute:
    async def test_returns_token(
        self, client: AsyncClient, db_session: AsyncSession
    ) -> None:
        await register_user(
            args=RegisterUserArgs(email="login@example.com", password="securepass123"),
            session=db_session,
        )
        response = await client.post(
            "/auth/login",
            data={"username": "login@example.com", "password": "securepass123"},
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    async def test_wrong_password_returns_422(
        self, client: AsyncClient, db_session: AsyncSession
    ) -> None:
        await register_user(
            args=RegisterUserArgs(
                email="wrongpw@example.com", password="securepass123"
            ),
            session=db_session,
        )
        response = await client.post(
            "/auth/login",
            data={"username": "wrongpw@example.com", "password": "badpassword"},
        )
        assert response.status_code == 422

    async def test_nonexistent_user_returns_422(self, client: AsyncClient) -> None:
        response = await client.post(
            "/auth/login",
            data={"username": "nobody@example.com", "password": "securepass123"},
        )
        assert response.status_code == 422
