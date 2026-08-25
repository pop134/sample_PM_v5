"""Activity feed business logic."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.pagination import Page, PageParams
from app.models.cook_log import CookLog
from app.models.user import User
from app.repositories.cook_log import CookLogRepository
from app.repositories.follow import FollowRepository


def personal_feed(db: Session, user: User, params: PageParams) -> Page[CookLog]:
    """Public cooks from the people ``user`` follows, most recent first."""

    author_ids = FollowRepository(db).following_ids(user.id)
    return CookLogRepository(db).public_feed(author_ids, params)
