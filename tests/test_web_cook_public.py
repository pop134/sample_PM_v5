def _login(client, username="cook"):
    client.post("/register", data={"email": f"{username}@example.com", "username": username, "password": "strong-pass-1"})
    return client.cookies.get("session")


def _public_cook(client, token):
    cid = client.post("/api/cooks", headers={"Authorization": f"Bearer {token}"}, json={"title": "Roast", "notes": "Tasty"}).json()["id"]
    client.patch(f"/api/cooks/{cid}", headers={"Authorization": f"Bearer {token}"}, json={"is_public": True})
    return cid


def test_public_cook_visible_to_anyone(client):
    token = _login(client, "owner")
    cid = _public_cook(client, token)
    client.cookies.clear()
    resp = client.get(f"/c/{cid}")
    assert resp.status_code == 200
    assert "Roast" in resp.text
    assert "Tasty" in resp.text
    assert "No reviews yet" in resp.text


def test_private_cook_hidden_from_others(client):
    token = _login(client, "owner")
    cid = client.post("/api/cooks", headers={"Authorization": f"Bearer {token}"}, json={"title": "Secret"}).json()["id"]
    client.cookies.clear()
    assert client.get(f"/c/{cid}").status_code == 404


def test_owner_can_view_private_public_page(client):
    token = _login(client, "owner")
    cid = client.post("/api/cooks", headers={"Authorization": f"Bearer {token}"}, json={"title": "Secret"}).json()["id"]
    resp = client.get(f"/c/{cid}")
    assert resp.status_code == 200
    assert "Manage" in resp.text


def test_rating_stars_shown(client):
    owner = _login(client, "owner")
    cid = _public_cook(client, owner)
    client.cookies.clear()
    rv = _login(client, "reviewer")
    client.post(f"/api/cooks/{cid}/reviews", headers={"Authorization": f"Bearer {rv}"}, json={"rating": 4})
    client.cookies.clear()
    resp = client.get(f"/c/{cid}")
    assert "1 review" in resp.text
    assert "★" in resp.text
