"""Final branding polish: favicon, about page and footer."""


def test_about_page_renders(client):
    resp = client.get("/about")
    assert resp.status_code == 200
    assert "About Cooking Companion" in resp.text
    # Anonymous visitors get a call to action.
    assert "Get started" in resp.text


def test_about_hides_cta_when_logged_in(client):
    client.post("/register", data={
        "email": "a@example.com", "username": "abouter", "password": "strong-pass-1"})
    resp = client.get("/about")
    assert "Get started" not in resp.text


def test_favicon_served(client):
    resp = client.get("/static/favicon.svg")
    assert resp.status_code == 200
    assert "svg" in resp.headers["content-type"]


def test_favicon_linked_in_head(client):
    assert '/static/favicon.svg' in client.get("/").text


def test_footer_has_about_link(client):
    assert '/about' in client.get("/").text
