"""Authentication business logic.

Services own the rules; routers stay thin. This module starts with account
registration and grows to cover login and session lifecycle in later work.
"""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.errors import ConflictError
from app.core.security import hash_password
from app.models.user import Profile, User
from app.repositories.user import UserRepository
from app.schemas.user import UserCreate


def register_user(db: Session, data: UserCreate) -> User:
    """Create a new account (with an empty profile) after uniqueness checks."""

    users = UserRepository(db)
    if users.email_exists(data.email):
        raise ConflictError("An account with this email already exists.")
    if users.username_exists(data.username):
        raise ConflictError("This username is already taken.")

    user = User(
        email=data.email,
        username=data.username,
        password_hash=hash_password(data.password),
        profile=Profile(),
    )
    users.add(user)
    db.commit()
    db.refresh(user)
    return user
