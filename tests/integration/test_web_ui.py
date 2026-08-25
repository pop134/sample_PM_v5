"""Component-level UI checks: navigation, error pages and form validation."""


def _register(client, username="uitester"):
    client.post("/register", data={
        "email": f"{username}@example.com", "username": username, "password": "strong-pass-1"})


def test_nav_when_logged_out(client):
    html = client.get("/").text
    assert "Log in" in html
    assert "Sign up" in html
    assert "Log out" not in html
    # Authenticated-only sections are not offered.
    assert ">Cooks<" not in html
    assert ">Feed<" not in html


def test_nav_when_logged_in(client):
    _register(client)
    html = client.get("/").text
    assert "Log out" in html
    for label in (">Recipes<", ">Search<", ">Discover<", ">Photos<", ">Cooks<", ">Feed<"):
        assert label in html


def test_unknown_recipe_page_is_friendly_404(client):
    resp = client.get("/recipes/999999")
    assert resp.status_code == 404
    assert "could not be found" in resp.text


def test_unknown_user_page_404(client):
    _register(client)
    resp = client.get("/u/999999")
    assert resp.status_code == 404
    assert "could not be found" in resp.text


def test_register_validation_rerenders_with_error(client):
    resp = client.post("/register", data={
        "email": "not-an-email", "username": "abc", "password": "strong-pass-1"})
    assert resp.status_code == 400
    assert "email" in resp.text.lower()


def test_login_bad_credentials_shows_error(client):
    _register(client, "realuser")
    client.cookies.clear()
    resp = client.post("/login", data={"identifier": "realuser", "password": "wrong-pass-xx"})
    assert resp.status_code == 401
    assert "Incorrect credentials" in resp.text


def test_recipe_form_requires_title(client):
    _register(client)
    resp = client.post("/recipes/new", data={
        "title": "", "description": "", "servings": "1",
        "ingredients": "", "steps": "", "is_published": "false"})
    assert resp.status_code == 400


def test_static_stylesheet_served(client):
    resp = client.get("/static/css/styles.css")
    assert resp.status_code == 200
    assert "text/css" in resp.headers["content-type"]


def test_footer_present_on_pages(client):
    assert "cook, capture, share" in client.get("/").text
