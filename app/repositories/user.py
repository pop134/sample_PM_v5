"""Data-access helpers for accounts."""

from __future__ import annotations

from sqlalchemy import func, or_, select

from app.core.pagination import Page, PageParams
from app.models.user import Profile, User
from app.repositories.base import Repository


class UserRepository(Repository[User]):
    model = User

    def get_by_email(self, email: str) -> User | None:
        # Emails are matched case-insensitively.
        return self.session.scalar(
            select(User).where(func.lower(User.email) == email.strip().lower())
        )

    def get_by_username(self, username: str) -> User | None:
        return self.session.scalar(
            select(User).where(func.lower(User.username) == username.strip().lower())
        )

    def email_exists(self, email: str) -> bool:
        return self.get_by_email(email) is not None

    def username_exists(self, username: str) -> bool:
        return self.get_by_username(username) is not None

    def search(self, query: str, params: PageParams) -> Page[User]:
        """Search active users by username or profile display name."""

        term = f"%{query.strip().lower()}%"
        base = (
            select(User)
            .outerjoin(Profile, Profile.user_id == User.id)
            .where(
                User.is_active.is_(True),
                or_(
                    func.lower(User.username).like(term),
                    func.lower(Profile.display_name).like(term),
                ),
            )
        )
        total = self.session.scalar(
            select(func.count()).select_from(base.subquery())
        )
        rows = self.session.scalars(
            base.order_by(User.username.asc())
            .offset(params.offset)
            .limit(params.limit)
        ).all()
        return Page.create(items=list(rows), total=total or 0, params=params)
