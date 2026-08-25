"""Server-rendered activity feed and discovery screens."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.pagination import resolve_page_params
from app.models.user import User
from app.schemas.feed import FeedItem
from app.services import feeds as feeds_service
from app.web.auth import optional_web_user
from app.web.templating import render

router = APIRouter(tags=["web"])


@router.get("/feed", response_class=HTMLResponse)
def home_feed(
    request: Request,
    page: int = Query(1, ge=1),
    user: User | None = Depends(optional_web_user),
    db: Session = Depends(get_db),
) -> HTMLResponse:
    if user is None:
        return RedirectResponse("/login", status_code=303)
    params = resolve_page_params(page=page, size=12)
    result = feeds_service.personal_feed(db, user, params)
    items = [FeedItem.from_cook(c) for c in result.items]
    return render(
        request,
        "feed.html",
        {"current_user": user, "page": result, "items": items},
    )


@router.get("/discover", response_class=HTMLResponse)
def discover_page(
    request: Request,
    page: int = Query(1, ge=1),
    user: User | None = Depends(optional_web_user),
    db: Session = Depends(get_db),
) -> HTMLResponse:
    params = resolve_page_params(page=page, size=12)
    result = feeds_service.discovery_feed(db, user, params)
    items = [FeedItem.from_cook(c) for c in result.items]
    return render(
        request,
        "discover.html",
        {"current_user": user, "page": result, "items": items},
    )
