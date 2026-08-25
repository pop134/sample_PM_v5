"""Activity feed business logic."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.pagination import Page, PageParams
from app.models.cook_log import CookLog
from app.models.user import User
from app.repositories.cook_log import CookLogRepository
from app.repositories.follow import FollowRepository


def personal_feed(db: Session, user: User, params: PageParams) -> Page[CookLog]:
    """Ranked feed of public cooks from the people ``user`` follows.

    Items are ranked by rating with a recency tiebreak (see the repository).
    """

    author_ids = FollowRepository(db).following_ids(user.id)
    return CookLogRepository(db).ranked_feed(author_ids, params)


def discovery_feed(db: Session, user: User | None, params: PageParams) -> Page[CookLog]:
    """Ranked public cooks to discover, excluding the viewer and those they follow."""

    exclude: list[int] = []
    if user is not None:
        exclude = [user.id, *FollowRepository(db).following_ids(user.id)]
    return CookLogRepository(db).discover(exclude, params)
