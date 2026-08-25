"""Follow/unfollow business logic."""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.core.errors import NotFoundError, ValidationError
from app.models.follow import Follow
from app.models.user import User
from app.repositories.follow import FollowRepository
from app.repositories.user import UserRepository


@dataclass(frozen=True)
class FollowStats:
    followers: int
    following: int
    is_following: bool


def _active_user(db: Session, user_id: int) -> User:
    user = UserRepository(db).get(user_id)
    if user is None or not user.is_active:
        raise NotFoundError("No such user.")
    return user


def follow(db: Session, follower: User, followee_id: int) -> None:
    """Follow another user (idempotent). Self-follow is rejected."""

    if follower.id == followee_id:
        raise ValidationError("You cannot follow yourself.")
    _active_user(db, followee_id)
    repo = FollowRepository(db)
    if not repo.is_following(follower.id, followee_id):
        repo.add(Follow(follower_id=follower.id, followee_id=followee_id))
        db.commit()


def unfollow(db: Session, follower: User, followee_id: int) -> None:
    repo = FollowRepository(db)
    link = repo.get_pair(follower.id, followee_id)
    if link is not None:
        repo.delete(link)
        db.commit()


def stats_for(db: Session, user_id: int, viewer: User | None) -> FollowStats:
    _active_user(db, user_id)
    repo = FollowRepository(db)
    is_following = (
        viewer is not None and repo.is_following(viewer.id, user_id)
    )
    return FollowStats(
        followers=repo.count_followers(user_id),
        following=repo.count_following(user_id),
        is_following=is_following,
    )
