"""Schemas for the activity feed."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class FeedItem(BaseModel):
    """One cook in the activity feed."""

    cook_id: int
    title: str
    author_id: int
    author_username: str
    started_at: datetime
    cover_media_id: int | None = None

    @classmethod
    def from_cook(cls, cook) -> "FeedItem":
        cover = cook.photos[0].media_id if cook.photos else None
        return cls(
            cook_id=cook.id,
            title=cook.display_title,
            author_id=cook.user_id,
            author_username=cook.user.username,
            started_at=cook.started_at,
            cover_media_id=cover,
        )


class FeedPage(BaseModel):
    items: list[FeedItem]
    total: int
    page: int
    size: int
