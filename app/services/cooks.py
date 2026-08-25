"""Cooking journal business logic."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.errors import NotFoundError
from app.core.pagination import Page, PageParams
from app.models.base import utcnow
from app.models.cook_log import CookLog
from app.models.user import User
from app.repositories.cook_log import CookLogRepository
from app.schemas.cook import CookStart, CookUpdate
from app.services import recipes as recipes_service


def start_cook(db: Session, user: User, data: CookStart) -> CookLog:
    """Begin a new cook, optionally against a recipe the user can see."""

    if data.recipe_id is not None:
        # Raises NotFound if the recipe is missing or a hidden draft.
        recipes_service.get_visible_recipe(db, data.recipe_id, user)

    log = CookLog(
        user_id=user.id,
        recipe_id=data.recipe_id,
        title=data.title,
        notes=data.notes,
        started_at=utcnow(),
    )
    CookLogRepository(db).add(log)
    db.commit()
    db.refresh(log)
    return log


def get_own_log(db: Session, user: User, log_id: int) -> CookLog:
    log = CookLogRepository(db).get_for_user(log_id, user.id)
    if log is None:
        raise NotFoundError("No such cook.")
    return log


def list_history(db: Session, user: User, params: PageParams) -> Page[CookLog]:
    return CookLogRepository(db).list_for_user(user.id, params)


def update_log(db: Session, user: User, log_id: int, data: CookUpdate) -> CookLog:
    log = get_own_log(db, user, log_id)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(log, field, value)
    db.commit()
    db.refresh(log)
    return log


def finish_cook(db: Session, user: User, log_id: int) -> CookLog:
    """Mark a cook finished (idempotent), stamping the finish time."""

    log = get_own_log(db, user, log_id)
    if not log.is_finished:
        log.is_finished = True
        log.finished_at = utcnow()
        db.commit()
        db.refresh(log)
    return log
