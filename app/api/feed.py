"""Activity feed endpoint."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import current_user, optional_current_user, page_params
from app.core.database import get_db
from app.core.pagination import PageParams
from app.models.user import User
from app.schemas.feed import FeedItem, FeedPage
from app.services import feeds as feeds_service

router = APIRouter(tags=["feed"])


@router.get("/feed", response_model=FeedPage)
def get_feed(
    params: PageParams = Depends(page_params),
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
) -> FeedPage:
    page = feeds_service.personal_feed(db, user, params)
    return FeedPage(
        items=[FeedItem.from_cook(c) for c in page.items],
        total=page.total,
        page=page.page,
        size=page.size,
    )


@router.get("/discover", response_model=FeedPage)
def discover(
    params: PageParams = Depends(page_params),
    user: User | None = Depends(optional_current_user),
    db: Session = Depends(get_db),
) -> FeedPage:
    page = feeds_service.discovery_feed(db, user, params)
    return FeedPage(
        items=[FeedItem.from_cook(c) for c in page.items],
        total=page.total,
        page=page.page,
        size=page.size,
    )
