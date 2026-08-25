def _login(client, username):
    client.post("/register", data={"email": f"{username}@example.com", "username": username, "password": "strong-pass-1"})
    return client.cookies.get("session")


def test_people_results_shown(client):
    _login(client, "alicecook")
    _login(client, "bobbaker")
    resp = client.get("/search", params={"q": "alice"})
    assert "alicecook" in resp.text
    assert "People" in resp.text


def test_type_filter_recipes_only(client):
    token = _login(client, "alicecook")
    client.post("/api/recipes", headers={"Authorization": f"Bearer {token}"},
                json={"title": "alice special", "servings": 1, "is_published": True, "ingredients": [], "steps": [], "tags": []})
    resp = client.get("/search", params={"q": "alice", "type": "recipes"})
    # Recipes section present, People section absent
    assert "alice special" in resp.text
    assert "<h2>People</h2>" not in resp.text


def test_type_filter_people_only(client):
    _login(client, "alicecook")
    resp = client.get("/search", params={"q": "alice", "type": "people"})
    assert "<h2>People</h2>" in resp.text
    assert "<h2>Recipes</h2>" not in resp.text


def test_filter_links_present(client):
    _login(client, "alicecook")
    resp = client.get("/search", params={"q": "alice"})
    assert "type=recipes" in resp.text
    assert "type=people" in resp.text
