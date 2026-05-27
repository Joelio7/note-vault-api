from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RegisterUserArgs:
    """Arguments for registering a new user."""

    email: str
    password: str
