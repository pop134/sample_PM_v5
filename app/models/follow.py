"""Follow relationship ORM model.

A directed edge: ``follower`` follows ``followee``. Each pair is unique and a
user cannot follow themselves (enforced in the service).
"""

from __future__ import annotations

from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import IntPrimaryKey, TimestampMixin


class Follow(IntPrimaryKey, TimestampMixin, Base):
    """One user following another."""

    __tablename__ = "follows"
    __table_args__ = (
        UniqueConstraint("follower_id", "followee_id", name="uq_follow_pair"),
    )

    follower_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    followee_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )

    follower: Mapped["User"] = relationship(foreign_keys=[follower_id])  # noqa: F821
    followee: Mapped["User"] = relationship(foreign_keys=[followee_id])  # noqa: F821

    def __repr__(self) -> str:  # pragma: no cover - debug aid
        return f"<Follow follower={self.follower_id} followee={self.followee_id}>"
