from __future__ import annotations

import uuid

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy.ext.asyncio import AsyncSession

from auth.security import decode_access_token
from db import get_one_or_none
from dependencies.database import get_session
from models.user import User

# tokenUrl must match the login route so the Swagger UI Authorize button
# points directly to the correct endpoint
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    session: AsyncSession = Depends(get_session),
) -> User:
    """
    Resolves the authenticated user from the Bearer token.

    Raises 401 if the token is missing, expired, or invalid.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        user_id = decode_access_token(token=token)
    except JWTError:
        raise credentials_exception

    user = await get_one_or_none(
        session=session,
        model=User,
        id=uuid.UUID(user_id),
    )
    if user is None:
        raise credentials_exception
    return user
