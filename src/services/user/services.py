from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from auth.security import create_access_token, hash_password, verify_password
from db import get_one_or_none
from error.exceptions.invalid_input import InvalidInput
from models.user import User

from .types import RegisterUserArgs


async def validate_email_not_taken(email: str, session: AsyncSession) -> None:
    """Validates that no existing user is registered with this email."""
    existing = await get_one_or_none(session=session, model=User, email=email)
    if existing is not None:
        raise InvalidInput("An account with this email already exists")


async def register_user(args: RegisterUserArgs, session: AsyncSession) -> User:
    """Creates a new user account with a hashed password."""
    await validate_email_not_taken(email=args.email, session=session)
    user = User(
        email=args.email,
        hashed_password=hash_password(args.password),
    )
    session.add(user)
    await session.flush()
    return user


async def login_user(email: str, password: str, session: AsyncSession) -> str:
    """
    Validates credentials and returns a signed JWT access token.

    Returns the same error for bad email or bad password to avoid
    leaking which accounts exist.
    """
    user = await get_one_or_none(session=session, model=User, email=email)
    if user is None or not verify_password(plain=password, hashed=user.hashed_password):
        raise InvalidInput("Invalid email or password")
    return create_access_token(subject=str(user.id))
