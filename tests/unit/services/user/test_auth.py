from __future__ import annotations

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from error.exceptions.invalid_input import InvalidInput
from services.user.services import login_user, register_user
from services.user.types import RegisterUserArgs


class TestRegisterUser:
    async def test_creates_user_successfully(self, db_session: AsyncSession) -> None:
        user = await register_user(
            args=RegisterUserArgs(email="new@test.com", password="password123"),
            session=db_session,
        )
        assert user.id is not None
        assert user.email == "new@test.com"

    async def test_hashes_password(self, db_session: AsyncSession) -> None:
        user = await register_user(
            args=RegisterUserArgs(email="hash@test.com", password="password123"),
            session=db_session,
        )
        assert user.hashed_password != "password123"

    async def test_duplicate_email_raises_invalid_input(
        self, db_session: AsyncSession
    ) -> None:
        await register_user(
            args=RegisterUserArgs(email="dupe@test.com", password="password123"),
            session=db_session,
        )
        with pytest.raises(InvalidInput):
            await register_user(
                args=RegisterUserArgs(email="dupe@test.com", password="otherpass123"),
                session=db_session,
            )


class TestLoginUser:
    async def test_returns_token_on_valid_credentials(
        self, db_session: AsyncSession
    ) -> None:
        await register_user(
            args=RegisterUserArgs(email="login@test.com", password="password123"),
            session=db_session,
        )
        token = await login_user(
            email="login@test.com",
            password="password123",
            session=db_session,
        )
        assert isinstance(token, str)
        assert len(token) > 0

    async def test_wrong_password_raises_invalid_input(
        self, db_session: AsyncSession
    ) -> None:
        await register_user(
            args=RegisterUserArgs(email="wrongpw@test.com", password="password123"),
            session=db_session,
        )
        with pytest.raises(InvalidInput):
            await login_user(
                email="wrongpw@test.com",
                password="wrongpass",
                session=db_session,
            )

    async def test_nonexistent_email_raises_invalid_input(
        self, db_session: AsyncSession
    ) -> None:
        with pytest.raises(InvalidInput):
            await login_user(
                email="nobody@test.com",
                password="password123",
                session=db_session,
            )
