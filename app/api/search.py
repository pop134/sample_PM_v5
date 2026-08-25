"""Search endpoints (recipes to start; users follow)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import page_params
from app.core.database import get_db
from app.core.pagination import PageParams
from app.schemas.recipe import RecipePage, RecipeSummary
from app.schemas.user import UserSearchPage, UserSummary
from app.services import search as search_service

router = APIRouter(prefix="/search", tags=["search"])


@router.get("/recipes", response_model=RecipePage)
def search_recipes(
    q: str = Query("", description="Search terms"),
    params: PageParams = Depends(page_params),
    db: Session = Depends(get_db),
) -> RecipePage:
    page = search_service.search_recipes(db, q, params)
    return RecipePage(
        items=[RecipeSummary.model_validate(r) for r in page.items],
        total=page.total,
        page=page.page,
        size=page.size,
    )


@router.get("/users", response_model=UserSearchPage)
def search_users(
    q: str = Query("", description="Search terms"),
    params: PageParams = Depends(page_params),
    db: Session = Depends(get_db),
) -> UserSearchPage:
    page = search_service.search_users(db, q, params)
    return UserSearchPage(
        items=[UserSummary.from_model(u) for u in page.items],
        total=page.total,
        page=page.page,
        size=page.size,
    )
