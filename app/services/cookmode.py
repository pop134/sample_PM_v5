"""Guided cook-mode business logic (serve steps and track progress)."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.cookmode import CookModeProgress
from app.models.recipe import Recipe
from app.models.user import User
from app.schemas.cookmode import CookModeState, CookStep
from app.services.recipes import get_visible_recipe


def list_steps(db: Session, recipe_id: int, viewer: User | None) -> list[CookStep]:
    """Return a recipe's ordered steps (visibility enforced)."""

    recipe = get_visible_recipe(db, recipe_id, viewer)
    return [
        CookStep(
            position=step.position,
            instruction=step.instruction,
            duration_seconds=step.duration_seconds,
        )
        for step in recipe.steps
    ]


def _state(recipe: Recipe, progress: CookModeProgress) -> CookModeState:
    steps = recipe.steps
    current = None
    if not progress.is_finished and 0 <= progress.current_step < len(steps):
        step = steps[progress.current_step]
        current = CookStep(
            position=step.position,
            instruction=step.instruction,
            duration_seconds=step.duration_seconds,
        )
    return CookModeState(
        recipe_id=recipe.id,
        total_steps=len(steps),
        current_step=progress.current_step,
        is_finished=progress.is_finished,
        step=current,
    )


def _get_progress(
    db: Session, user: User, recipe_id: int
) -> CookModeProgress | None:
    return db.scalar(
        select(CookModeProgress).where(
            CookModeProgress.user_id == user.id,
            CookModeProgress.recipe_id == recipe_id,
        )
    )


def start(db: Session, user: User, recipe_id: int) -> CookModeState:
    """Begin (or restart) guided cooking for a recipe at the first step."""

    recipe = get_visible_recipe(db, recipe_id, user)
    progress = _get_progress(db, user, recipe_id)
    if progress is None:
        progress = CookModeProgress(user_id=user.id, recipe_id=recipe_id)
        db.add(progress)
    progress.current_step = 0
    progress.is_finished = not recipe.steps  # empty recipe is finished at once
    db.commit()
    db.refresh(progress)
    return _state(recipe, progress)
