"""Data-access helpers for recipes and tags."""

from __future__ import annotations

from sqlalchemy import func, or_, select

from app.core.pagination import Page, PageParams
from app.models.recipe import Recipe, Tag, recipe_tags
from app.repositories.base import Repository


class RecipeRepository(Repository[Recipe]):
    model = Recipe

    def list_published(self, params: PageParams) -> Page[Recipe]:
        """Return published recipes, newest first."""

        total = self.session.scalar(
            select(func.count()).select_from(Recipe).where(Recipe.is_published.is_(True))
        )
        rows = self.session.scalars(
            select(Recipe)
            .where(Recipe.is_published.is_(True))
            .order_by(Recipe.created_at.desc(), Recipe.id.desc())
            .offset(params.offset)
            .limit(params.limit)
        ).all()
        return Page.create(items=list(rows), total=total or 0, params=params)

    def list_for_owner(self, owner_id: int, params: PageParams) -> Page[Recipe]:
        """Return all of an owner's recipes (published or not), newest first."""

        total = self.session.scalar(
            select(func.count()).select_from(Recipe).where(Recipe.owner_id == owner_id)
        )
        rows = self.session.scalars(
            select(Recipe)
            .where(Recipe.owner_id == owner_id)
            .order_by(Recipe.created_at.desc(), Recipe.id.desc())
            .offset(params.offset)
            .limit(params.limit)
        ).all()
        return Page.create(items=list(rows), total=total or 0, params=params)


    def search_published(self, query: str, params: PageParams) -> Page[Recipe]:
        """Search published recipes by title, description or tag name.

        Matching is case-insensitive and substring-based. Recipes are returned
        newest first and de-duplicated across tag matches.
        """

        term = f"%{query.strip().lower()}%"
        tag_match = (
            select(recipe_tags.c.recipe_id)
            .join(Tag, Tag.id == recipe_tags.c.tag_id)
            .where(func.lower(Tag.name).like(term))
            .scalar_subquery()
        )
        condition = or_(
            func.lower(Recipe.title).like(term),
            func.lower(Recipe.description).like(term),
            Recipe.id.in_(tag_match),
        )
        base = select(Recipe).where(Recipe.is_published.is_(True), condition)

        total = self.session.scalar(
            select(func.count()).select_from(base.subquery())
        )
        rows = self.session.scalars(
            base.order_by(Recipe.created_at.desc(), Recipe.id.desc())
            .offset(params.offset)
            .limit(params.limit)
        ).all()
        return Page.create(items=list(rows), total=total or 0, params=params)


class TagRepository(Repository[Tag]):
    model = Tag

    def get_or_create(self, name: str) -> Tag:
        """Return the tag with ``name``, creating it if necessary.

        Names are normalised (trimmed, lower-cased) so tags are deduplicated
        regardless of how they were typed.
        """

        normalised = name.strip().lower()
        tag = self.session.scalar(select(Tag).where(Tag.name == normalised))
        if tag is None:
            tag = Tag(name=normalised)
            self.session.add(tag)
            self.session.flush()
        return tag
