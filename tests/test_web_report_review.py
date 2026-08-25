def _login(client, username):
    client.post("/register", data={"email": f"{username}@example.com", "username": username, "password": "strong-pass-1"})
    return client.cookies.get("session")


def _public_cook(client, token):
    cid = client.post("/api/cooks", headers={"Authorization": f"Bearer {token}"}, json={"title": "Roast"}).json()["id"]
    client.patch(f"/api/cooks/{cid}", headers={"Authorization": f"Bearer {token}"}, json={"is_public": True})
    return cid


def _add_review(client, cid, username, rating=4):
    _login(client, username)
    client.post(f"/c/{cid}/review", data={"rating": str(rating), "comment": "hi"})
    rid_page = client.get(f"/c/{cid}")
    client.cookies.clear()
    return rid_page


def test_report_button_shown_to_others(client):
    owner = _login(client, "owner")
    cid = _public_cook(client, owner)
    client.cookies.clear()
    _add_review(client, cid, "reviewer")
    # A different logged-in user sees the report control
    _login(client, "viewer")
    resp = client.get(f"/c/{cid}")
    assert "Report" in resp.text


def test_report_review_flow(client, session_factory):
    from app.models import Report
    owner = _login(client, "owner")
    cid = _public_cook(client, owner)
    client.cookies.clear()
    _add_review(client, cid, "reviewer")
    # find review id
    from app.models import Review
    db = session_factory()
    review_id = db.query(Review).first().id
    db.close()
    _login(client, "viewer")
    resp = client.post(f"/c/{cid}/reviews/{review_id}/report", data={"reason": "spam"}, follow_redirects=False)
    assert resp.status_code == 303
    assert "reported=1" in resp.headers["location"]
    # confirmation banner
    assert "reported for moderation" in client.get(f"/c/{cid}?reported=1").text
    # a report row exists
    db = session_factory()
    assert db.query(Report).count() == 1
    db.close()


def test_author_does_not_see_report_on_own_review(client):
    owner = _login(client, "owner")
    cid = _public_cook(client, owner)
    client.cookies.clear()
    _login(client, "reviewer")
    client.post(f"/c/{cid}/review", data={"rating": "4", "comment": "mine"})
    resp = client.get(f"/c/{cid}")
    # reviewer viewing own review: no report control for their own row
    assert "/report" not in resp.text
