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


def _review(client, cid, username, rating):
    t = _login(client, username)
    client.post(f"/api/cooks/{cid}/reviews", headers=_auth(t), json={"rating": rating})


def test_higher_rated_ranks_first(client):
    alice = _login(client, "alice")
    chef = _login(client, "chefbob")
    cid_chef = _uid(client, chef)
    # older, highly-rated cook
    good = _public_cook(client, chef, "Great Dish")
    # newer, unrated cook
    plain = _public_cook(client, chef, "Plain Dish")
    _review(client, good, "raterone", 5)
    _review(client, good, "ratertwo", 5)
    # alice follows chef
    client.post(f"/api/users/{cid_chef}/follow", headers=_auth(alice))
    items = client.get("/api/feed", headers=_auth(alice)).json()["items"]
    assert items[0]["title"] == "Great Dish"
    assert items[1]["title"] == "Plain Dish"


def test_equal_rating_recency_tiebreak(client):
    alice = _login(client, "alice")
    chef = _login(client, "chefbob")
    cid_chef = _uid(client, chef)
    first = _public_cook(client, chef, "First")
    second = _public_cook(client, chef, "Second")
    client.post(f"/api/users/{cid_chef}/follow", headers=_auth(alice))
    items = client.get("/api/feed", headers=_auth(alice)).json()["items"]
    # Both unrated -> newest (Second) first
    assert items[0]["title"] == "Second"


def test_feed_pagination(client):
    alice = _login(client, "alice")
    chef = _login(client, "chefbob")
    cid_chef = _uid(client, chef)
    for i in range(5):
        _public_cook(client, chef, f"Cook{i}")
    client.post(f"/api/users/{cid_chef}/follow", headers=_auth(alice))
    p1 = client.get("/api/feed", headers=_auth(alice), params={"page": 1, "size": 2}).json()
    assert p1["total"] == 5
    assert len(p1["items"]) == 2
