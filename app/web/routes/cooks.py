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


@router.get("/cooks/{log_id}/edit", response_class=HTMLResponse)
def edit_cook_form(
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
    own_photos = _own_gallery(db, user)
    attached_ids = {p.media_id for p in log.photos}
    return render(
        request,
        "cook_edit.html",
        {
            "current_user": user,
            "cook": log,
            "own_photos": own_photos,
            "attached_ids": attached_ids,
        },
    )


def _own_gallery(db, user):
    from app.services import media as media_service

    return media_service.list_own(db, user, resolve_page_params(page=1, size=48)).items


@router.post("/cooks/{log_id}/edit")
def edit_cook_submit(
    log_id: int,
    notes: str = Form(""),
    outcome: str = Form(""),
    self_rating: str = Form(""),
    is_public: bool = Form(False),
    user: User | None = Depends(optional_web_user),
    db: Session = Depends(get_db),
):
    if user is None:
        return RedirectResponse("/login", status_code=303)
    from app.schemas.cook import CookUpdate

    rating = int(self_rating) if self_rating.strip().isdigit() else None
    data = CookUpdate(
        notes=notes.strip() or None,
        outcome=outcome.strip() or None,
        self_rating=rating,
        is_public=is_public,
    )
    try:
        cooks_service.update_log(db, user, log_id, data)
    except AppError:
        return RedirectResponse("/cooks", status_code=303)
    return RedirectResponse(f"/cooks/{log_id}", status_code=303)


@router.post("/cooks/{log_id}/finish")
def finish_cook_submit(
    log_id: int,
    user: User | None = Depends(optional_web_user),
    db: Session = Depends(get_db),
):
    if user is None:
        return RedirectResponse("/login", status_code=303)
    try:
        cooks_service.finish_cook(db, user, log_id)
    except AppError:
        pass
    return RedirectResponse(f"/cooks/{log_id}", status_code=303)


@router.post("/cooks/{log_id}/photos/attach")
def attach_cook_photo_web(
    log_id: int,
    media_id: int = Form(...),
    user: User | None = Depends(optional_web_user),
    db: Session = Depends(get_db),
):
    if user is None:
        return RedirectResponse("/login", status_code=303)
    try:
        cooks_service.attach_photo(db, user, log_id, media_id)
    except AppError:
        pass
    return RedirectResponse(f"/cooks/{log_id}/edit", status_code=303)


@router.post("/cooks/{log_id}/photos/detach")
def detach_cook_photo_web(
    log_id: int,
    media_id: int = Form(...),
    user: User | None = Depends(optional_web_user),
    db: Session = Depends(get_db),
):
    if user is None:
        return RedirectResponse("/login", status_code=303)
    try:
        cooks_service.detach_photo(db, user, log_id, media_id)
    except AppError:
        pass
    return RedirectResponse(f"/cooks/{log_id}/edit", status_code=303)


@router.get("/c/{log_id}", response_class=HTMLResponse)
def public_cook_page(
    request: Request,
    log_id: int,
    reported: int = Query(0),
    user: User | None = Depends(optional_web_user),
    db: Session = Depends(get_db),
) -> HTMLResponse:
    from app.repositories.review import ReviewRepository

    try:
        cook = cooks_service.get_viewable_cook(db, log_id, user)
    except AppError:
        return render(
            request,
            "not_found.html",
            {"current_user": user, "message": "That cook could not be found."},
            status_code=404,
        )
    reviews_repo = ReviewRepository(db)
    summary = reviews_repo.rating_summary_for_cook(cook.id)
    reviews = reviews_repo.list_for_cook(
        cook.id, resolve_page_params(page=1, size=50)
    ).items
    is_owner = user is not None and cook.user_id == user.id
    my_review = None
    if user is not None and not is_owner:
        my_review = reviews_repo.get_by_cook_and_reviewer(cook.id, user.id)
    return render(
        request,
        "cook_public.html",
        {
            "current_user": user,
            "cook": cook,
            "rating_count": summary.count,
            "rating_average": summary.rounded,
            "reviews": reviews,
            "is_owner": is_owner,
            "can_review": user is not None and not is_owner and cook.is_public,
            "my_review": my_review,
            "reported": bool(reported),
        },
    )


@router.post("/c/{log_id}/review")
def submit_review(
    log_id: int,
    rating: int = Form(...),
    comment: str = Form(""),
    user: User | None = Depends(optional_web_user),
    db: Session = Depends(get_db),
):
    if user is None:
        return RedirectResponse("/login", status_code=303)
    from app.repositories.review import ReviewRepository
    from app.schemas.review import ReviewCreate, ReviewUpdate
    from app.services import reviews as reviews_service

    existing = ReviewRepository(db).get_by_cook_and_reviewer(log_id, user.id)
    clean_comment = comment.strip() or None
    try:
        if existing is None:
            reviews_service.create_review(
                db, user, log_id, ReviewCreate(rating=rating, comment=clean_comment)
            )
        else:
            reviews_service.update_review(
                db, user, existing.id, ReviewUpdate(rating=rating, comment=clean_comment)
            )
    except AppError:
        pass
    return RedirectResponse(f"/c/{log_id}", status_code=303)


@router.post("/c/{log_id}/review/delete")
def delete_my_review(
    log_id: int,
    user: User | None = Depends(optional_web_user),
    db: Session = Depends(get_db),
):
    if user is None:
        return RedirectResponse("/login", status_code=303)
    from app.repositories.review import ReviewRepository
    from app.services import reviews as reviews_service

    existing = ReviewRepository(db).get_by_cook_and_reviewer(log_id, user.id)
    if existing is not None:
        try:
            reviews_service.delete_review(db, user, existing.id)
        except AppError:
            pass
    return RedirectResponse(f"/c/{log_id}", status_code=303)


@router.post("/c/{log_id}/reviews/{review_id}/report")
def report_review_web(
    log_id: int,
    review_id: int,
    reason: str = Form(""),
    user: User | None = Depends(optional_web_user),
    db: Session = Depends(get_db),
):
    if user is None:
        return RedirectResponse("/login", status_code=303)
    from app.schemas.report import ReportCreate
    from app.services import moderation as moderation_service

    clean = reason.strip() or "Reported as inappropriate"
    try:
        moderation_service.report_review(db, user, review_id, ReportCreate(reason=clean))
    except AppError:
        pass
    return RedirectResponse(f"/c/{log_id}?reported=1", status_code=303)
