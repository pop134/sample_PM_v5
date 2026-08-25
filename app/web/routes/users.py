"""Public user pages and follow actions."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.errors import AppError
from app.core.pagination import resolve_page_params
from app.models.user import User
from app.repositories.cook_log import CookLogRepository
from app.services import follows as follows_service
from app.services import profiles as profiles_service
from app.web.auth import optional_web_user
from app.web.templating import render

router = APIRouter(tags=["web"])


@router.get("/u/{user_id}", response_class=HTMLResponse)
def public_user(
    request: Request,
    user_id: int,
    user: User | None = Depends(optional_web_user),
    db: Session = Depends(get_db),
) -> HTMLResponse:
    try:
        account, profile = profiles_service.get_public_profile(db, user_id)
    except AppError:
        return render(
            request,
            "not_found.html",
            {"current_user": user, "message": "That user could not be found."},
            status_code=404,
        )
    stats = follows_service.stats_for(db, user_id, user)
    cooks = CookLogRepository(db).public_feed(
        [user_id], resolve_page_params(page=1, size=24)
    ).items
    return render(
        request,
        "user_public.html",
        {
            "current_user": user,
            "account": account,
            "profile": profile,
            "stats": stats,
            "cooks": cooks,
            "is_self": user is not None and user.id == user_id,
        },
    )


@router.post("/u/{user_id}/follow")
def follow_action(
    user_id: int,
    user: User | None = Depends(optional_web_user),
    db: Session = Depends(get_db),
):
    if user is None:
        return RedirectResponse("/login", status_code=303)
    try:
        follows_service.follow(db, user, user_id)
    except AppError:
        pass
    return RedirectResponse(f"/u/{user_id}", status_code=303)


@router.post("/u/{user_id}/unfollow")
def unfollow_action(
    user_id: int,
    user: User | None = Depends(optional_web_user),
    db: Session = Depends(get_db),
):
    if user is None:
        return RedirectResponse("/login", status_code=303)
    follows_service.unfollow(db, user, user_id)
    return RedirectResponse(f"/u/{user_id}", status_code=303)
