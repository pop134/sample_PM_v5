def _login(client, username="cook"):
    client.post("/register", data={"email": f"{username}@example.com", "username": username, "password": "strong-pass-1"})
    return client.cookies.get("session")


def _recipe(client, token, title, published=True):
    client.post("/api/recipes", headers={"Authorization": f"Bearer {token}"},
                json={"title": title, "servings": 1, "is_published": published, "ingredients": [], "steps": [], "tags": []})


def test_search_page_prompts_without_query(client):
    resp = client.get("/search")
    assert resp.status_code == 200
    assert "Enter a search term" in resp.text


def test_search_finds_recipe(client):
    token = _login(client)
    _recipe(client, token, "Tomato Pasta")
    resp = client.get("/search", params={"q": "pasta"})
    assert "Tomato Pasta" in resp.text


def test_search_no_results_message(client):
    token = _login(client)
    _recipe(client, token, "Beef Stew")
    resp = client.get("/search", params={"q": "sushi"})
    assert "No recipes match" in resp.text


def test_search_available_in_nav(client):
    assert "/search" in client.get("/").text
