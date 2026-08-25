"""End-to-end journeys through the server-rendered UI."""

import io

from PIL import Image


def _png():
    buf = io.BytesIO()
    Image.new("RGB", (320, 240), (200, 120, 60)).save(buf, format="PNG")
    return buf.getvalue()


def _register(client, username):
    return client.post("/register", data={
        "email": f"{username}@example.com", "username": username,
        "password": "strong-pass-1"}, follow_redirects=False)


def test_cook_creates_recipe_and_publishes_cook_through_ui(client):
    # A user signs up through the web UI (auto-signed-in via cookie).
    resp = _register(client, "webchef")
    assert resp.status_code == 303
    assert "session" in resp.cookies

    # Home now greets the signed-in user.
    assert "Log out" in client.get("/").text

    # Create a recipe through the form.
    created = client.post("/recipes/new", data={
        "title": "Web Focaccia",
        "description": "Airy and salty",
        "servings": "6",
        "ingredients": "Flour | 500 | g\nWater | 400 | ml",
        "steps": "Mix everything\nBake until golden",
        "is_published": "true",
    }, follow_redirects=False)
    assert created.status_code == 303
    recipe_url = created.headers["location"]

    # It appears on the recipe detail and in the browse list.
    detail = client.get(recipe_url)
    assert "Web Focaccia" in detail.text
    assert "Flour" in detail.text
    assert "Web Focaccia" in client.get("/recipes").text

    # Log a cook against the recipe.
    recipe_id = recipe_url.rsplit("/", 1)[1]
    started = client.post("/cooks/new", data={
        "recipe_id": recipe_id, "notes": "First attempt"}, follow_redirects=False)
    cook_url = started.headers["location"]
    cook_id = cook_url.rsplit("/", 1)[1]

    # Edit the cook: notes, rating, make it public.
    client.post(f"/cooks/{cook_id}/edit", data={
        "notes": "Great crumb", "outcome": "great", "self_rating": "5", "is_public": "true"})
    client.post(f"/cooks/{cook_id}/finish")

    public = client.get(f"/c/{cook_id}")
    assert "Web Focaccia" in public.text
    assert "Great crumb" in public.text

    # A second user signs up, follows the chef, and reviews the cook.
    client.cookies.clear()
    _register(client, "webfan")
    # Discover the chef's public cook.
    assert "Web Focaccia" in client.get("/discover").text
    # Write a review from the public cook page.
    client.post(f"/c/{cook_id}/review", data={"rating": "4", "comment": "Loved the crust"})
    reviewed = client.get(f"/c/{cook_id}")
    assert "Loved the crust" in reviewed.text
    assert "webfan" in reviewed.text


def test_photo_upload_and_gallery_through_ui(client):
    _register(client, "shutterbug")
    # Upload a photo through the web form.
    resp = client.post("/photos/upload",
                       files={"file": ("dish.png", io.BytesIO(_png()), "image/png")})
    assert "Photo saved" in resp.text
    # It shows up in the gallery.
    gallery = client.get("/photos")
    assert "/thumb" in gallery.text
