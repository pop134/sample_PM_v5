def _login(client, username):
    client.post("/register", data={"email": f"{username}@example.com", "username": username, "password": "strong-pass-1"})
    return client.cookies.get("session")


def _public_cook(client, token):
    cid = client.post("/api/cooks", headers={"Authorization": f"Bearer {token}"}, json={"title": "Roast"}).json()["id"]
    client.patch(f"/api/cooks/{cid}", headers={"Authorization": f"Bearer {token}"}, json={"is_public": True})
    return cid


def test_owner_sees_no_review_form(client):
    owner = _login(client, "owner")
    cid = _public_cook(client, owner)
    resp = client.get(f"/c/{cid}")
    assert "Write a review" not in resp.text


def test_anonymous_prompted_to_login(client):
    owner = _login(client, "owner")
    cid = _public_cook(client, owner)
    client.cookies.clear()
    assert "to write a review" in client.get(f"/c/{cid}").text


def test_write_update_delete_review(client):
    owner = _login(client, "owner")
    cid = _public_cook(client, owner)
    client.cookies.clear()
    _login(client, "reviewer")
    # Form is shown
    assert "Write a review" in client.get(f"/c/{cid}").text
    # Create
    resp = client.post(f"/c/{cid}/review", data={"rating": "5", "comment": "Superb"}, follow_redirects=False)
    assert resp.status_code == 303
    page = client.get(f"/c/{cid}")
    assert "Superb" in page.text
    assert "Your review" in page.text
    # Update (no duplicate; still one review)
    client.post(f"/c/{cid}/review", data={"rating": "2", "comment": "Changed my mind"})
    page = client.get(f"/c/{cid}")
    assert "Changed my mind" in page.text
    assert "1 review" in page.text
    # Delete
    client.post(f"/c/{cid}/review/delete")
    page = client.get(f"/c/{cid}")
    assert "No reviews yet" in page.text


def test_cannot_review_own_cook_via_ui(client):
    owner = _login(client, "owner")
    cid = _public_cook(client, owner)
    # owner posting is ignored (service raises, redirect back, no review)
    client.post(f"/c/{cid}/review", data={"rating": "5", "comment": "self"})
    assert "No reviews yet" in client.get(f"/c/{cid}").text
