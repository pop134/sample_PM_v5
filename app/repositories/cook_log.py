"""Data-access helpers for the cooking journal."""

from __future__ import annotations

from sqlalchemy import func, select

from app.core.pagination import Page, PageParams
from app.models.cook_log import CookLog
from app.models.review import Review
from app.repositories.base import Repository


class CookLogRepository(Repository[CookLog]):
    model = CookLog

    def list_for_user(self, user_id: int, params: PageParams) -> Page[CookLog]:
        """Return a user's cook logs, most recently started first."""

        total = self.session.scalar(
            select(func.count()).select_from(CookLog).where(CookLog.user_id == user_id)
        )
        rows = self.session.scalars(
            select(CookLog)
            .where(CookLog.user_id == user_id)
            .order_by(CookLog.started_at.desc(), CookLog.id.desc())
            .offset(params.offset)
            .limit(params.limit)
        ).all()
        return Page.create(items=list(rows), total=total or 0, params=params)

    def get_for_user(self, log_id: int, user_id: int) -> CookLog | None:
        return self.session.scalar(
            select(CookLog).where(CookLog.id == log_id, CookLog.user_id == user_id)
        )

    def public_feed(self, author_ids: list[int], params: PageParams) -> Page[CookLog]:
        """Return public cooks by the given authors, most recent first."""

        if not author_ids:
            return Page.create(items=[], total=0, params=params)
        condition = CookLog.user_id.in_(author_ids), CookLog.is_public.is_(True)
        total = self.session.scalar(
            select(func.count()).select_from(CookLog).where(*condition)
        )
        rows = self.session.scalars(
            select(CookLog)
            .where(*condition)
            .order_by(CookLog.started_at.desc(), CookLog.id.desc())
            .offset(params.offset)
            .limit(params.limit)
        ).all()
        return Page.create(items=list(rows), total=total or 0, params=params)

    def discover(self, exclude_author_ids: list[int], params: PageParams) -> Page[CookLog]:
        """Ranked public cooks NOT by the excluded authors (for discovery)."""

        avg_rating = (
            select(
                Review.cook_log_id.label("cook_log_id"),
                func.avg(Review.rating).label("avg_rating"),
            )
            .where(Review.is_hidden.is_(False))
            .group_by(Review.cook_log_id)
            .subquery()
        )
        score = func.coalesce(avg_rating.c.avg_rating, 0.0)

        condition = [CookLog.is_public.is_(True)]
        if exclude_author_ids:
            condition.append(CookLog.user_id.notin_(exclude_author_ids))

        total = self.session.scalar(
            select(func.count()).select_from(CookLog).where(*condition)
        )
        rows = self.session.scalars(
            select(CookLog)
            .outerjoin(avg_rating, avg_rating.c.cook_log_id == CookLog.id)
            .where(*condition)
            .order_by(score.desc(), CookLog.started_at.desc(), CookLog.id.desc())
            .offset(params.offset)
            .limit(params.limit)
        ).all()
        return Page.create(items=list(rows), total=total or 0, params=params)

    def ranked_feed(self, author_ids: list[int], params: PageParams) -> Page[CookLog]:
        """Return public cooks by the given authors, ranked for relevance.

        Ranking favours better-rated cooks first (mean of visible reviews,
        treating unrated cooks as 0) and breaks ties by recency. Pagination is
        applied on the ranked result.
        """

        if not author_ids:
            return Page.create(items=[], total=0, params=params)

        condition = CookLog.user_id.in_(author_ids), CookLog.is_public.is_(True)
        avg_rating = (
            select(
                Review.cook_log_id.label("cook_log_id"),
                func.avg(Review.rating).label("avg_rating"),
            )
            .where(Review.is_hidden.is_(False))
            .group_by(Review.cook_log_id)
            .subquery()
        )
        score = func.coalesce(avg_rating.c.avg_rating, 0.0)

        total = self.session.scalar(
            select(func.count()).select_from(CookLog).where(*condition)
        )
        rows = self.session.scalars(
            select(CookLog)
            .outerjoin(avg_rating, avg_rating.c.cook_log_id == CookLog.id)
            .where(*condition)
            .order_by(score.desc(), CookLog.started_at.desc(), CookLog.id.desc())
            .offset(params.offset)
            .limit(params.limit)
        ).all()
        return Page.create(items=list(rows), total=total or 0, params=params)
