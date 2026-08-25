def _login(client, username):
    client.post("/api/auth/register", json={"email": f"{username}@example.com", "username": username, "password": "strong-pass-1"})
    return client.post("/api/auth/login", json={"identifier": username, "password": "strong-pass-1"}).json()["access_token"]


def _auth(t):
    return {"Authorization": f"Bearer {t}"}


def test_search_by_username(client):
    _login(client, "alicecook")
    _login(client, "bobbaker")
    resp = client.get("/api/search/users", params={"q": "alice"})
    assert resp.status_code == 200
    assert resp.json()["total"] == 1
    assert resp.json()["items"][0]["username"] == "alicecook"


def test_search_by_display_name(client):
    token = _login(client, "chef")
    client.patch("/api/me/profile", headers=_auth(token), json={"display_name": "Grill Master"})
    resp = client.get("/api/search/users", params={"q": "grill"})
    assert resp.json()["total"] == 1
    assert resp.json()["items"][0]["display_name"] == "Grill Master"


def test_empty_query_returns_nothing(client):
    _login(client, "someone")
    assert client.get("/api/search/users", params={"q": ""}).json()["total"] == 0


def test_user_search_is_public(client):
    _login(client, "publicuser")
    assert client.get("/api/search/users", params={"q": "public"}).json()["total"] == 1
