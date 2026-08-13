"""Server-rendered profile screens (view to start; edit follows)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.user import User
from app.services import profiles as profiles_service
from app.web.auth import optional_web_user
from app.web.templating import render

router = APIRouter(tags=["web"])


@router.get("/profile", response_class=HTMLResponse)
def view_profile(
    request: Request,
    user: User | None = Depends(optional_web_user),
    db: Session = Depends(get_db),
) -> HTMLResponse:
    if user is None:
        return RedirectResponse("/login", status_code=303)
    profile = profiles_service.get_own_profile(db, user)
    return render(
        request,
        "profile.html",
        {"current_user": user, "profile": profile},
    )
