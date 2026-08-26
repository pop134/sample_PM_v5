"""UAT polish: friendly errors and accessibility touches."""


def _login(client, username="polisher"):
    client.post("/register", data={
        "email": f"{username}@example.com", "username": username, "password": "strong-pass-1"})


def test_unknown_web_page_returns_friendly_html_404(client):
    resp = client.get("/definitely-not-a-real-page")
    assert resp.status_code == 404
    assert "text/html" in resp.headers["content-type"]
    assert "could not be found" in resp.text
    # Still a full page with site chrome.
    assert "cook, capture, share" in resp.text


def test_unknown_api_route_returns_json_404(client):
    resp = client.get("/api/nope")
    assert resp.status_code == 404
    assert "application/json" in resp.headers["content-type"]
    assert "error" in resp.json()


def test_pages_have_meta_description(client):
    assert 'name="description"' in client.get("/").text


def test_skip_link_present(client):
    assert "Skip to content" in client.get("/").text


def test_active_nav_marked(client):
    # On the recipes page the Recipes link is marked current.
    html = client.get("/recipes").text
    assert 'href="/recipes" aria-current="page"' in html
