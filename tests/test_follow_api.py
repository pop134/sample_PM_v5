def _login(client, username):
    client.post("/api/auth/register", json={"email": f"{username}@example.com", "username": username, "password": "strong-pass-1"})
    return client.post("/api/auth/login", json={"identifier": username, "password": "strong-pass-1"}).json()["access_token"]


def _auth(t):
    return {"Authorization": f"Bearer {t}"}


def _uid(client, token):
    return client.get("/api/auth/me", headers=_auth(token)).json()["id"]


def test_follow_and_unfollow(client):
    a = _login(client, "alice")
    b = _login(client, "bob")
    bid = _uid(client, b)
    assert client.post(f"/api/users/{bid}/follow", headers=_auth(a)).status_code == 204
    stats = client.get(f"/api/users/{bid}/follow-stats", headers=_auth(a)).json()
    assert stats["followers"] == 1
    assert stats["is_following"] is True
    # idempotent
    client.post(f"/api/users/{bid}/follow", headers=_auth(a))
    assert client.get(f"/api/users/{bid}/follow-stats", headers=_auth(a)).json()["followers"] == 1
    # unfollow
    assert client.delete(f"/api/users/{bid}/follow", headers=_auth(a)).status_code == 204
    assert client.get(f"/api/users/{bid}/follow-stats", headers=_auth(a)).json()["followers"] == 0


def test_cannot_follow_self(client):
    a = _login(client, "alice")
    aid = _uid(client, a)
    assert client.post(f"/api/users/{aid}/follow", headers=_auth(a)).status_code == 422


def test_follow_unknown_user(client):
    a = _login(client, "alice")
    assert client.post("/api/users/9999/follow", headers=_auth(a)).status_code == 404


def test_followers_and_following_lists(client):
    a = _login(client, "alice")
    b = _login(client, "bob")
    c = _login(client, "carol")
    aid = _uid(client, a); bid = _uid(client, b)
    client.post(f"/api/users/{aid}/follow", headers=_auth(b))
    client.post(f"/api/users/{aid}/follow", headers=_auth(c))
    followers = client.get(f"/api/users/{aid}/followers").json()
    assert followers["total"] == 2
    following = client.get(f"/api/users/{bid}/following").json()
    assert following["total"] == 1
    assert following["items"][0]["username"] == "alice"


def test_follow_requires_auth(client):
    assert client.post("/api/users/1/follow").status_code == 401
