"""Recipe ORM models.

A ``Recipe`` is owned by a user and is composed of ordered ingredients (added
here) and ordered steps and tags (added alongside). Quantities are stored as
plain numbers with a free-form unit so scaling and unit conversion can operate
on them later.
"""

from __future__ import annotations

from typing import Optional

from sqlalchemy import Boolean, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import IntPrimaryKey, TimestampMixin


class Recipe(IntPrimaryKey, TimestampMixin, Base):
    """A cookable recipe owned by a user."""

    __tablename__ = "recipes"

    owner_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    # Base number of servings the quantities below are written for.
    servings: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    is_published: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )

    owner: Mapped["User"] = relationship()  # noqa: F821
    ingredients: Mapped[list["Ingredient"]] = relationship(
        back_populates="recipe",
        cascade="all, delete-orphan",
        order_by="Ingredient.position",
        passive_deletes=True,
    )

    def __repr__(self) -> str:  # pragma: no cover - debug aid
        return f"<Recipe id={self.id} title={self.title!r}>"


class Ingredient(IntPrimaryKey, Base):
    """A single ingredient line belonging to a recipe."""

    __tablename__ = "ingredients"

    recipe_id: Mapped[int] = mapped_column(
        ForeignKey("recipes.id", ondelete="CASCADE"), nullable=False, index=True
    )
    # 0-based ordering within the recipe.
    position: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    quantity: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    unit: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    recipe: Mapped["Recipe"] = relationship(back_populates="ingredients")

    def __repr__(self) -> str:  # pragma: no cover - debug aid
        return f"<Ingredient id={self.id} name={self.name!r}>"
