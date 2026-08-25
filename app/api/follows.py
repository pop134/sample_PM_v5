"""Follow relationship endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import current_user, optional_current_user, page_params
from app.core.database import get_db
from app.core.pagination import PageParams
from app.models.user import User
from app.repositories.follow import FollowRepository
from app.schemas.user import UserSearchPage, UserSummary
from app.services import follows as follows_service

router = APIRouter(prefix="/users", tags=["follows"])


@router.post("/{user_id}/follow", status_code=status.HTTP_204_NO_CONTENT)
def follow_user(
    user_id: int,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
) -> None:
    follows_service.follow(db, user, user_id)


@router.delete("/{user_id}/follow", status_code=status.HTTP_204_NO_CONTENT)
def unfollow_user(
    user_id: int,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
) -> None:
    follows_service.unfollow(db, user, user_id)


@router.get("/{user_id}/follow-stats")
def follow_stats(
    user_id: int,
    viewer: User | None = Depends(optional_current_user),
    db: Session = Depends(get_db),
) -> dict:
    stats = follows_service.stats_for(db, user_id, viewer)
    return {
        "followers": stats.followers,
        "following": stats.following,
        "is_following": stats.is_following,
    }


def _page(page) -> UserSearchPage:
    return UserSearchPage(
        items=[UserSummary.from_model(u) for u in page.items],
        total=page.total,
        page=page.page,
        size=page.size,
    )


@router.get("/{user_id}/followers", response_model=UserSearchPage)
def list_followers(
    user_id: int,
    params: PageParams = Depends(page_params),
    db: Session = Depends(get_db),
) -> UserSearchPage:
    return _page(FollowRepository(db).list_followers(user_id, params))


@router.get("/{user_id}/following", response_model=UserSearchPage)
def list_following(
    user_id: int,
    params: PageParams = Depends(page_params),
    db: Session = Depends(get_db),
) -> UserSearchPage:
    return _page(FollowRepository(db).list_following(user_id, params))
