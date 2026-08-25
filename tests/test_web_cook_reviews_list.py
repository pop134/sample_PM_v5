def _login(client, username):
    client.post("/register", data={"email": f"{username}@example.com", "username": username, "password": "strong-pass-1"})
    return client.cookies.get("session")


def _public_cook(client, token):
    cid = client.post("/api/cooks", headers={"Authorization": f"Bearer {token}"}, json={"title": "Roast"}).json()["id"]
    client.patch(f"/api/cooks/{cid}", headers={"Authorization": f"Bearer {token}"}, json={"is_public": True})
    return cid


def _review(client, cid, username, rating, comment):
    t = _login(client, username)
    client.post(f"/api/cooks/{cid}/reviews", headers={"Authorization": f"Bearer {t}"}, json={"rating": rating, "comment": comment})
    client.cookies.clear()


def test_reviews_listed_on_public_page(client):
    owner = _login(client, "owner")
    cid = _public_cook(client, owner)
    client.cookies.clear()
    _review(client, cid, "revalice", 5, "Loved it")
    _review(client, cid, "revbob", 3, "It was ok")
    resp = client.get(f"/c/{cid}")
    assert "revalice" in resp.text
    assert "Loved it" in resp.text
    assert "revbob" in resp.text
    assert "2 reviews" in resp.text


def test_no_reviews_message(client):
    owner = _login(client, "owner")
    cid = _public_cook(client, owner)
    client.cookies.clear()
    resp = client.get(f"/c/{cid}")
    assert "No reviews yet" in resp.text
