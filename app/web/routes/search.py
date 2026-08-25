"""Server-rendered search screen (recipes to start; people follow)."""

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


@router.get("/search", response_class=HTMLResponse)
def search_page(
    request: Request,
    q: str = Query(""),
    page: int = Query(1, ge=1),
    user: User | None = Depends(optional_web_user),
    db: Session = Depends(get_db),
) -> HTMLResponse:
    params = resolve_page_params(page=page, size=12)
    recipes = search_service.search_recipes(db, q, params)
    return render(
        request,
        "search.html",
        {"current_user": user, "q": q, "recipes": recipes},
    )
