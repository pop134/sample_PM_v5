def _login(client, username):
    client.post("/register", data={"email": f"{username}@example.com", "username": username, "password": "strong-pass-1"})
    return client.cookies.get("session")


def _uid(client, token):
    return client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"}).json()["id"]


def _public_cook(client, token, title):
    cid = client.post("/api/cooks", headers={"Authorization": f"Bearer {token}"}, json={"title": title}).json()["id"]
    client.patch(f"/api/cooks/{cid}", headers={"Authorization": f"Bearer {token}"}, json={"is_public": True})
    return cid


def test_feed_requires_login(client):
    resp = client.get("/feed", follow_redirects=False)
    assert resp.status_code == 303
    assert resp.headers["location"] == "/login"


def test_empty_feed_message(client):
    _login(client, "alice")
    assert "Your feed is empty" in client.get("/feed").text


def test_feed_shows_followed_cooks(client):
    bob = _login(client, "bob")
    bid = _uid(client, bob)
    _public_cook(client, bob, "Bob Roast")
    client.cookies.clear()
    alice = _login(client, "alice")
    client.post(f"/api/users/{bid}/follow", headers={"Authorization": f"Bearer {alice}"})
    resp = client.get("/feed")
    assert "Bob Roast" in resp.text
    assert "by bob" in resp.text


def test_feed_in_nav(client):
    _login(client, "alice")
    assert "/feed" in client.get("/").text
