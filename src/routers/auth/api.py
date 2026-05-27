from __future__ import annotations

from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from dependencies.database import get_session
from schemas.auth.requests import RegisterRequest
from schemas.auth.responses import TokenResponse, UserResponse
from services.user.services import login_user, register_user
from services.user.types import RegisterUserArgs

router = APIRouter()


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register_route(
    body: RegisterRequest,
    session: AsyncSession = Depends(get_session),
) -> UserResponse:
    """
    Create a new user account.

    Returns the created user. Does not issue a token — call /login after
    registering to receive an access token.
    """
    user = await register_user(
        args=RegisterUserArgs(email=body.email, password=body.password),
        session=session,
    )
    return UserResponse.model_validate(user)


@router.post("/login", response_model=TokenResponse)
async def login_route(
    form_data: OAuth2PasswordRequestForm = Depends(),
    session: AsyncSession = Depends(get_session),
) -> TokenResponse:
    """
    Authenticate and receive a Bearer token.

    Accepts standard OAuth2 form data. The **username** field must contain
    the user's email address. Use the returned `access_token` as a Bearer
    token on all protected endpoints.
    """
    token = await login_user(
        email=form_data.username,
        password=form_data.password,
        session=session,
    )
    return TokenResponse(access_token=token, token_type="bearer")
