"""Server-rendered recipe screens (browse to start; detail follows)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.pagination import resolve_page_params
from app.models.user import User
from app.services import recipes as recipes_service
from app.web.auth import optional_web_user
from app.web.templating import render

router = APIRouter(tags=["web"])


@router.get("/recipes", response_class=HTMLResponse)
def browse_recipes(
    request: Request,
    page: int = Query(1, ge=1),
    user: User | None = Depends(optional_web_user),
    db: Session = Depends(get_db),
) -> HTMLResponse:
    params = resolve_page_params(page=page, size=12)
    result = recipes_service.list_published(db, params)
    return render(
        request,
        "recipes_list.html",
        {"current_user": user, "page": result},
    )
