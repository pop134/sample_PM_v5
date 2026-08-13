"""Profile business logic."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.errors import NotFoundError
from app.models.user import Profile, User
from app.repositories.user import UserRepository


def get_own_profile(db: Session, user: User) -> Profile:
    """Return the user's profile, creating an empty one if it is missing."""

    if user.profile is None:
        user.profile = Profile()
        db.commit()
        db.refresh(user)
    return user.profile


def get_public_profile(db: Session, user_id: int) -> tuple[User, Profile]:
    """Return the account and profile for ``user_id`` (public view)."""

    user = UserRepository(db).get(user_id)
    if user is None or not user.is_active:
        raise NotFoundError("No such user.")
    if user.profile is None:
        user.profile = Profile()
        db.commit()
        db.refresh(user)
    return user, user.profile
