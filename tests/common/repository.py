from __future__ import annotations

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from models.note import Note
from models.user import User


async def create_test_user(
    session: AsyncSession,
    email: str | None = None,
) -> User:
    user = User(
        email=email or f"user-{uuid.uuid4().hex[:6]}@test.com",
        hashed_password="hashed_fake_password",
    )
    session.add(user)
    await session.flush()
    return user


async def create_test_note(
    session: AsyncSession,
    user: User | None = None,
    content: str | None = None,
    title: str | None = None,
) -> Note:
    if user is None:
        user = await create_test_user(session=session)
    note = Note(
        content=content or f"Test note content {uuid.uuid4().hex[:6]}",
        title=title or f"Test note title {uuid.uuid4().hex[:6]}",
        user_id=user.id,
    )
    session.add(note)
    await session.flush()
    return note
