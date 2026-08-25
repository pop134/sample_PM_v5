"""Server-rendered cooking-journal screens (log & history; detail edit follows)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Form, Query, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.errors import AppError
from app.core.pagination import resolve_page_params
from app.models.user import User
from app.schemas.cook import CookStart
from app.services import cooks as cooks_service
from app.services import recipes as recipes_service
from app.web.auth import optional_web_user
from app.web.templating import render

router = APIRouter(tags=["web"])


@router.get("/cooks", response_class=HTMLResponse)
def cook_history(
    request: Request,
    page: int = Query(1, ge=1),
    user: User | None = Depends(optional_web_user),
    db: Session = Depends(get_db),
) -> HTMLResponse:
    if user is None:
        return RedirectResponse("/login", status_code=303)
    params = resolve_page_params(page=page, size=15)
    result = cooks_service.list_history(db, user, params)
    return render(request, "cooks_history.html", {"current_user": user, "page": result})


@router.get("/cooks/new", response_class=HTMLResponse)
def new_cook_form(
    request: Request,
    recipe_id: int | None = Query(None),
    user: User | None = Depends(optional_web_user),
    db: Session = Depends(get_db),
) -> HTMLResponse:
    if user is None:
        return RedirectResponse("/login", status_code=303)
    recipe = None
    if recipe_id is not None:
        try:
            recipe = recipes_service.get_visible_recipe(db, recipe_id, user)
        except AppError:
            recipe = None
    return render(request, "cook_new.html", {"current_user": user, "recipe": recipe})


@router.post("/cooks/new")
def new_cook_submit(
    request: Request,
    title: str = Form(""),
    recipe_id: str = Form(""),
    notes: str = Form(""),
    user: User | None = Depends(optional_web_user),
    db: Session = Depends(get_db),
):
    if user is None:
        return RedirectResponse("/login", status_code=303)

    parsed_recipe_id = int(recipe_id) if recipe_id.strip().isdigit() else None
    data = CookStart(
        recipe_id=parsed_recipe_id,
        title=title.strip() or None,
        notes=notes.strip() or None,
    )
    try:
        log = cooks_service.start_cook(db, user, data)
    except AppError as exc:
        return render(
            request,
            "cook_new.html",
            {"current_user": user, "recipe": None, "error": exc.message},
            status_code=exc.status_code,
        )
    return RedirectResponse(f"/cooks/{log.id}", status_code=303)


@router.get("/cooks/{log_id}", response_class=HTMLResponse)
def cook_detail(
    request: Request,
    log_id: int,
    user: User | None = Depends(optional_web_user),
    db: Session = Depends(get_db),
) -> HTMLResponse:
    if user is None:
        return RedirectResponse("/login", status_code=303)
    try:
        log = cooks_service.get_own_log(db, user, log_id)
    except AppError:
        return render(
            request,
            "not_found.html",
            {"current_user": user, "message": "That cook could not be found."},
            status_code=404,
        )
    return render(request, "cook_detail.html", {"current_user": user, "cook": log})
