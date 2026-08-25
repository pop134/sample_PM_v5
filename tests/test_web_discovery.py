def _login(client, username):
    client.post("/register", data={"email": f"{username}@example.com", "username": username, "password": "strong-pass-1"})
    return client.cookies.get("session")


def _uid(client, token):
    return client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"}).json()["id"]


def _public_cook(client, token, title):
    cid = client.post("/api/cooks", headers={"Authorization": f"Bearer {token}"}, json={"title": title}).json()["id"]
    client.patch(f"/api/cooks/{cid}", headers={"Authorization": f"Bearer {token}"}, json={"is_public": True})
    return cid


def test_discover_public(client):
    bob = _login(client, "bobcook")
    _public_cook(client, bob, "Bob Dish")
    client.cookies.clear()
    resp = client.get("/discover")
    assert resp.status_code == 200
    assert "Bob Dish" in resp.text


def test_public_user_page(client):
    bob = _login(client, "bobcook")
    _public_cook(client, bob, "Bob Dish")
    bid = _uid(client, bob)
    client.cookies.clear()
    resp = client.get(f"/u/{bid}")
    assert resp.status_code == 200
    assert "bobcook" in resp.text
    assert "Bob Dish" in resp.text


def test_follow_and_unfollow_from_user_page(client):
    bob = _login(client, "bobcook")
    bid = _uid(client, bob)
    _public_cook(client, bob, "Bob Dish")
    client.cookies.clear()
    _login(client, "alice")
    # follow
    resp = client.post(f"/u/{bid}/follow", follow_redirects=False)
    assert resp.status_code == 303
    page = client.get(f"/u/{bid}")
    assert "Unfollow" in page.text
    assert "1 follower" in page.text
    # unfollow
    client.post(f"/u/{bid}/unfollow")
    page = client.get(f"/u/{bid}")
    assert "Follow" in page.text


def test_no_follow_button_for_self(client):
    bob = _login(client, "bobcook")
    bid = _uid(client, bob)
    resp = client.get(f"/u/{bid}")
    assert "/follow" not in resp.text


def test_unknown_user_404(client):
    _login(client, "alice")
    assert client.get("/u/9999").status_code == 404


def test_follow_requires_login(client):
    resp = client.post("/u/1/follow", follow_redirects=False)
    assert resp.status_code == 303
    assert resp.headers["location"] == "/login"
