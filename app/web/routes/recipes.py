"""Server-rendered recipe screens (browse to start; detail follows)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Form, Query, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.errors import NotFoundError
from app.core.pagination import resolve_page_params
from app.models.user import User
from app.schemas.recipe import RecipeCreate
from app.services import recipes as recipes_service
from app.web import recipe_forms
from app.web.auth import optional_web_user
from app.web.templating import render

router = APIRouter(tags=["web"])


@router.get("/recipes", response_class=HTMLResponse)
def browse_recipes(
    request: Request,
    page: int = Query(1, ge=1),
    user: User | None = Depends(optional_web_user),
    db: Session = Depends(get_db),
) -> HTMLResponse:
    params = resolve_page_params(page=page, size=12)
    result = recipes_service.list_published(db, params)
    return render(
        request,
        "recipes_list.html",
        {"current_user": user, "page": result},
    )


# Registered before the "/recipes/{recipe_id}" route so "new" is not captured
# as an id.
@router.get("/recipes/new", response_class=HTMLResponse)
def new_recipe_form(
    request: Request,
    user: User | None = Depends(optional_web_user),
) -> HTMLResponse:
    if user is None:
        return RedirectResponse("/login", status_code=303)
    return render(
        request,
        "recipe_form.html",
        {"current_user": user, "mode": "new", "values": {}, "action": "/recipes/new"},
    )


@router.post("/recipes/new")
def create_recipe_submit(
    request: Request,
    title: str = Form(""),
    description: str = Form(""),
    servings: int = Form(1),
    ingredients: str = Form(""),
    steps: str = Form(""),
    is_published: bool = Form(False),
    user: User | None = Depends(optional_web_user),
    db: Session = Depends(get_db),
):
    if user is None:
        return RedirectResponse("/login", status_code=303)

    values = {
        "title": title,
        "description": description,
        "servings": servings,
        "ingredients": ingredients,
        "steps": steps,
        "is_published": is_published,
    }
    try:
        data = RecipeCreate(
            title=title,
            description=description.strip() or None,
            servings=servings,
            is_published=is_published,
            ingredients=recipe_forms.parse_ingredients(ingredients),
            steps=recipe_forms.parse_steps(steps),
            tags=[],
        )
    except ValidationError as exc:
        message = exc.errors()[0].get("msg", "Invalid input")
        return render(
            request,
            "recipe_form.html",
            {
                "current_user": user,
                "mode": "new",
                "values": values,
                "action": "/recipes/new",
                "error": message,
            },
            status_code=400,
        )

    recipe = recipes_service.create_recipe(db, user, data)
    return RedirectResponse(f"/recipes/{recipe.id}", status_code=303)


@router.get("/recipes/{recipe_id}", response_class=HTMLResponse)
def recipe_detail(
    request: Request,
    recipe_id: int,
    user: User | None = Depends(optional_web_user),
    db: Session = Depends(get_db),
) -> HTMLResponse:
    try:
        recipe = recipes_service.get_visible_recipe(db, recipe_id, user)
    except NotFoundError:
        return render(
            request,
            "not_found.html",
            {"current_user": user, "message": "That recipe could not be found."},
            status_code=404,
        )
    is_owner = user is not None and recipe.owner_id == user.id
    return render(
        request,
        "recipe_detail.html",
        {"current_user": user, "recipe": recipe, "is_owner": is_owner},
    )
