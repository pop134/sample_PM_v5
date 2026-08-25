"""Search across the catalogue (recipes to start; users follow)."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.pagination import Page, PageParams
from app.models.recipe import Recipe
from app.repositories.recipe import RecipeRepository


def search_recipes(db: Session, query: str, params: PageParams) -> Page[Recipe]:
    """Return published recipes matching ``query`` (empty query -> no results)."""

    if not query or not query.strip():
        return Page.create(items=[], total=0, params=params)
    return RecipeRepository(db).search_published(query, params)
