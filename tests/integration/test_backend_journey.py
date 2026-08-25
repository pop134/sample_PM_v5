"""End-to-end backend journeys exercising several features together."""

import io

from PIL import Image


def _png(color=(120, 80, 40)):
    buf = io.BytesIO()
    Image.new("RGB", (400, 300), color).save(buf, format="PNG")
    return buf.getvalue()


def _register_login(client, username):
    client.post("/api/auth/register", json={
        "email": f"{username}@example.com", "username": username, "password": "strong-pass-1"})
    token = client.post("/api/auth/login", json={
        "identifier": username, "password": "strong-pass-1"}).json()["access_token"]
    return token


def _auth(t):
    return {"Authorization": f"Bearer {t}"}


def test_full_cooking_and_review_journey(client, session_factory):
    from app.models import User

    # A chef registers, sets up a profile, and publishes a recipe with a photo.
    chef = _register_login(client, "chefchris")
    chef_id = client.get("/api/auth/me", headers=_auth(chef)).json()["id"]
    client.patch("/api/me/profile", headers=_auth(chef),
                 json={"display_name": "Chris the Chef", "preferences": {"units": "metric"}})

    photo_id = client.post("/api/media", headers=_auth(chef),
                           files={"file": ("dish.png", io.BytesIO(_png()), "image/png")}).json()["id"]

    recipe = client.post("/api/recipes", headers=_auth(chef), json={
        "title": "Ragu alla Bolognese",
        "description": "A slow-cooked classic",
        "servings": 4,
        "is_published": True,
        "ingredients": [{"name": "Beef mince", "quantity": 500, "unit": "g"}],
        "steps": [{"instruction": "Brown the mince", "duration_seconds": 600}],
        "tags": ["Italian", "dinner"],
    }).json()
    assert recipe["tags"] == ["dinner", "italian"]

    # The chef logs a public cook of that recipe with the photo.
    cook = client.post("/api/cooks", headers=_auth(chef), json={"recipe_id": recipe["id"]}).json()
    client.post(f"/api/cooks/{cook['id']}/photos", headers=_auth(chef), json={"media_id": photo_id})
    client.patch(f"/api/cooks/{cook['id']}", headers=_auth(chef),
                 json={"notes": "Turned out great", "outcome": "great", "self_rating": 5, "is_public": True})
    client.post(f"/api/cooks/{cook['id']}/finish", headers=_auth(chef))

    # A fan registers, follows the chef, sees the cook in their feed, and reviews it.
    fan = _register_login(client, "hungryfan")
    client.post(f"/api/users/{chef_id}/follow", headers=_auth(fan))

    feed = client.get("/api/feed", headers=_auth(fan)).json()
    assert feed["total"] == 1
    assert feed["items"][0]["cook_id"] == cook["id"]

    review = client.post(f"/api/cooks/{cook['id']}/reviews", headers=_auth(fan),
                         json={"rating": 4, "comment": "Delicious!"})
    assert review.status_code == 201

    rating = client.get(f"/api/cooks/{cook['id']}/rating").json()
    assert rating == {"count": 1, "average": 4.0}

    # Search finds the published recipe and the chef.
    assert client.get("/api/search/recipes", params={"q": "bolognese"}).json()["total"] == 1
    assert client.get("/api/search/users", params={"q": "chris"}).json()["total"] == 1

    # A troll leaves an abusive review; another user reports it; staff hides it.
    troll = _register_login(client, "trollface")
    bad = client.post(f"/api/cooks/{cook['id']}/reviews", headers=_auth(troll),
                      json={"rating": 1, "comment": "garbage"}).json()
    reporter = _register_login(client, "goodcitizen")
    report = client.post(f"/api/reviews/{bad['id']}/report", headers=_auth(reporter),
                         json={"reason": "abusive"}).json()

    # Promote goodcitizen to staff and resolve the report by hiding the review.
    db = session_factory()
    db.query(User).filter(User.username == "goodcitizen").update({"is_staff": True})
    db.commit()
    db.close()
    client.post(f"/api/moderation/reports/{report['id']}/resolve", headers=_auth(reporter),
                json={"action": "hide"})

    # The hidden review no longer counts; only the fan's review remains.
    final = client.get(f"/api/cooks/{cook['id']}/rating").json()
    assert final == {"count": 1, "average": 4.0}
    listed = client.get(f"/api/cooks/{cook['id']}/reviews").json()
    assert listed["total"] == 1
    assert listed["items"][0]["reviewer_username"] == "hungryfan"


def test_scaling_and_cookmode_journey(client):
    chef = _register_login(client, "scaler")
    recipe = client.post("/api/recipes", headers=_auth(chef), json={
        "title": "Pancakes", "servings": 2, "is_published": True,
        "ingredients": [{"name": "Flour", "quantity": 200, "unit": "g"}],
        "steps": [{"instruction": "Mix"}, {"instruction": "Fry", "duration_seconds": 120}],
        "tags": [],
    }).json()

    # Scale the recipe to 4 servings -> quantities double.
    scaled = client.get(f"/api/recipes/{recipe['id']}/scaled", params={"servings": 4})
    assert scaled.status_code == 200
    body = scaled.json()
    assert body["base_servings"] == 2
    assert body["servings"] == 4
    assert body["ingredients"][0]["quantity"] == 400
