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


def test_discover_public_for_anonymous(client):
    chef = _login(client, "chefbob")
    _public_cook(client, chef, "Open Dish")
    client.post("/api/cooks", headers=_auth(chef), json={"title": "Hidden"})  # private
    resp = client.get("/api/discover")  # no auth
    assert resp.status_code == 200
    assert resp.json()["total"] == 1
    assert resp.json()["items"][0]["title"] == "Open Dish"


def test_discover_excludes_self_and_followed(client):
    alice = _login(client, "alice")
    bob = _login(client, "bob")
    carol = _login(client, "carol")
    bid = _uid(client, bob)
    _public_cook(client, alice, "Alice Dish")   # self -> excluded
    _public_cook(client, bob, "Bob Dish")       # followed -> excluded
    _public_cook(client, carol, "Carol Dish")   # not followed -> shown
    client.post(f"/api/users/{bid}/follow", headers=_auth(alice))
    items = client.get("/api/discover", headers=_auth(alice)).json()
    titles = [i["title"] for i in items["items"]]
    assert titles == ["Carol Dish"]


def test_discover_ranks_by_rating(client):
    chef = _login(client, "chefbob")
    a = _public_cook(client, chef, "Aaa")
    b = _public_cook(client, chef, "Bbb")
    rater = _login(client, "rater")
    client.post(f"/api/cooks/{b}/reviews", headers=_auth(rater), json={"rating": 5})
    items = client.get("/api/discover").json()["items"]
    assert items[0]["title"] == "Bbb"
