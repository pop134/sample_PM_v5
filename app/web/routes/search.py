"""Server-rendered search screen (recipes and people, with a type filter)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.pagination import resolve_page_params
from app.models.user import User
from app.services import search as search_service
from app.web.auth import optional_web_user
from app.web.templating import render

router = APIRouter(tags=["web"])

# Which result types the filter offers.
SEARCH_TYPES = ("all", "recipes", "people")


@router.get("/search", response_class=HTMLResponse)
def search_page(
    request: Request,
    q: str = Query(""),
    type: str = Query("all"),
    page: int = Query(1, ge=1),
    user: User | None = Depends(optional_web_user),
    db: Session = Depends(get_db),
) -> HTMLResponse:
    kind = type if type in SEARCH_TYPES else "all"
    params = resolve_page_params(page=page, size=12)

    recipes = None
    people = None
    if q:
        if kind in ("all", "recipes"):
            recipes = search_service.search_recipes(db, q, params)
        if kind in ("all", "people"):
            people = search_service.search_users(db, q, params)

    return render(
        request,
        "search.html",
        {
            "current_user": user,
            "q": q,
            "kind": kind,
            "recipes": recipes,
            "people": people,
        },
    )
