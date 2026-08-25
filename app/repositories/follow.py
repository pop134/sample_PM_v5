"""Data-access helpers for follow relationships."""

from __future__ import annotations

from sqlalchemy import func, select

from app.core.pagination import Page, PageParams
from app.models.follow import Follow
from app.models.user import User
from app.repositories.base import Repository


class FollowRepository(Repository[Follow]):
    model = Follow

    def get_pair(self, follower_id: int, followee_id: int) -> Follow | None:
        return self.session.scalar(
            select(Follow).where(
                Follow.follower_id == follower_id,
                Follow.followee_id == followee_id,
            )
        )

    def is_following(self, follower_id: int, followee_id: int) -> bool:
        return self.get_pair(follower_id, followee_id) is not None

    def count_followers(self, user_id: int) -> int:
        return self.session.scalar(
            select(func.count()).select_from(Follow).where(Follow.followee_id == user_id)
        ) or 0

    def count_following(self, user_id: int) -> int:
        return self.session.scalar(
            select(func.count()).select_from(Follow).where(Follow.follower_id == user_id)
        ) or 0

    def following_ids(self, user_id: int) -> list[int]:
        return list(
            self.session.scalars(
                select(Follow.followee_id).where(Follow.follower_id == user_id)
            ).all()
        )

    def _page_of_users(self, id_column, match_id: int, params: PageParams) -> Page[User]:
        join_col = (
            Follow.follower_id if id_column is Follow.followee_id else Follow.followee_id
        )
        base = (
            select(User)
            .join(Follow, User.id == join_col)
            .where(id_column == match_id)
            .order_by(User.username.asc())
        )
        total = self.session.scalar(select(func.count()).select_from(base.subquery()))
        rows = self.session.scalars(
            base.offset(params.offset).limit(params.limit)
        ).all()
        return Page.create(items=list(rows), total=total or 0, params=params)

    def list_followers(self, user_id: int, params: PageParams) -> Page[User]:
        return self._page_of_users(Follow.followee_id, user_id, params)

    def list_following(self, user_id: int, params: PageParams) -> Page[User]:
        return self._page_of_users(Follow.follower_id, user_id, params)
