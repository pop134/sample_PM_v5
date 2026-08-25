def _login(client, username="cook"):
    client.post("/api/auth/register", json={"email": f"{username}@example.com", "username": username, "password": "strong-pass-1"})
    return client.post("/api/auth/login", json={"identifier": username, "password": "strong-pass-1"}).json()["access_token"]


def _auth(t):
    return {"Authorization": f"Bearer {t}"}


def _recipe(client, token, title, desc="", tags=None, published=True):
    return client.post("/api/recipes", headers=_auth(token),
                       json={"title": title, "description": desc, "servings": 1, "is_published": published,
                             "ingredients": [], "steps": [], "tags": tags or []}).json()["id"]


def test_search_by_title(client):
    token = _login(client)
    _recipe(client, token, "Tomato Pasta")
    _recipe(client, token, "Beef Stew")
    resp = client.get("/api/search/recipes", params={"q": "pasta"})
    assert resp.status_code == 200
    assert resp.json()["total"] == 1
    assert resp.json()["items"][0]["title"] == "Tomato Pasta"


def test_search_by_description_and_tag(client):
    token = _login(client)
    _recipe(client, token, "Mystery Dish", desc="A spicy curry", tags=["dinner"])
    assert client.get("/api/search/recipes", params={"q": "spicy"}).json()["total"] == 1
    assert client.get("/api/search/recipes", params={"q": "dinner"}).json()["total"] == 1


def test_search_excludes_drafts(client):
    token = _login(client)
    _recipe(client, token, "Secret Pasta", published=False)
    assert client.get("/api/search/recipes", params={"q": "pasta"}).json()["total"] == 0


def test_search_is_case_insensitive(client):
    token = _login(client)
    _recipe(client, token, "Tomato Pasta")
    assert client.get("/api/search/recipes", params={"q": "PASTA"}).json()["total"] == 1


def test_empty_query_returns_nothing(client):
    token = _login(client)
    _recipe(client, token, "Tomato Pasta")
    assert client.get("/api/search/recipes", params={"q": ""}).json()["total"] == 0


def test_search_is_public(client):
    token = _login(client)
    _recipe(client, token, "Public Pasta")
    # No auth header
    assert client.get("/api/search/recipes", params={"q": "pasta"}).json()["total"] == 1
