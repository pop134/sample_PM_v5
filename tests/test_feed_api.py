def _login(client, username):
    client.post("/api/auth/register", json={"email": f"{username}@example.com", "username": username, "password": "strong-pass-1"})
    return client.post("/api/auth/login", json={"identifier": username, "password": "strong-pass-1"}).json()["access_token"]


def _auth(t):
    return {"Authorization": f"Bearer {t}"}


def _uid(client, token):
    return client.get("/api/auth/me", headers=_auth(token)).json()["id"]


def _public_cook(client, token, title):
    cid = client.post("/api/cooks", headers=_auth(token), json={"title": title}).json()["id"]
    client.patch(f"/api/cooks/{cid}", headers=_auth(token), json={"is_public": True})
    return cid


def test_feed_shows_followed_public_cooks(client):
    alice = _login(client, "alice")
    bob = _login(client, "bob")
    bid = _uid(client, bob)
    _public_cook(client, bob, "Bob Roast")
    # Private cook should not surface
    client.post("/api/cooks", headers=_auth(bob), json={"title": "Bob Secret"})
    # Alice follows bob
    client.post(f"/api/users/{bid}/follow", headers=_auth(alice))
    feed = client.get("/api/feed", headers=_auth(alice)).json()
    assert feed["total"] == 1
    assert feed["items"][0]["title"] == "Bob Roast"
    assert feed["items"][0]["author_username"] == "bob"


def test_feed_empty_without_follows(client):
    alice = _login(client, "alice")
    bob = _login(client, "bob")
    _public_cook(client, bob, "Bob Roast")
    assert client.get("/api/feed", headers=_auth(alice)).json()["total"] == 0


def test_feed_excludes_unfollowed(client):
    alice = _login(client, "alice")
    bob = _login(client, "bob")
    carol = _login(client, "carol")
    bid = _uid(client, bob)
    _public_cook(client, bob, "Bob Roast")
    _public_cook(client, carol, "Carol Cake")
    client.post(f"/api/users/{bid}/follow", headers=_auth(alice))
    feed = client.get("/api/feed", headers=_auth(alice)).json()
    assert feed["total"] == 1


def test_feed_requires_auth(client):
    assert client.get("/api/feed").status_code == 401
