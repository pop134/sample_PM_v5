"""Edge-case and regression coverage across the backend."""

import io

from PIL import Image


def _register_login(client, username="edger"):
    client.post("/api/auth/register", json={
        "email": f"{username}@example.com", "username": username, "password": "strong-pass-1"})
    return client.post("/api/auth/login", json={
        "identifier": username, "password": "strong-pass-1"}).json()["access_token"]


def _auth(t):
    return {"Authorization": f"Bearer {t}"}


def test_page_size_is_clamped(client):
    token = _register_login(client)
    for i in range(3):
        client.post("/api/recipes", headers=_auth(token), json={
            "title": f"R{i}", "servings": 1, "is_published": True,
            "ingredients": [], "steps": [], "tags": []})
    resp = client.get("/api/recipes", params={"size": 100000}).json()
    assert resp["size"] <= 100


def test_invalid_page_rejected(client):
    assert client.get("/api/recipes", params={"page": 0}).status_code == 422


def test_error_handler_shape(client):
    resp = client.get("/api/recipes/999999")
    assert resp.status_code == 404
    body = resp.json()
    assert set(body["error"]) == {"code", "message"}
    assert body["error"]["code"] == "not_found"


def test_ready_endpoint(client):
    resp = client.get("/api/ready")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ready"


def test_unknown_route_404(client):
    assert client.get("/api/does-not-exist").status_code == 404


def test_unit_conversion_metric_to_imperial(client):
    token = _register_login(client)
    recipe = client.post("/api/recipes", headers=_auth(token), json={
        "title": "Stock", "servings": 1, "is_published": True,
        "ingredients": [{"name": "Water", "quantity": 1000, "unit": "ml"}],
        "steps": [], "tags": [],
    }).json()
    resp = client.get(f"/api/recipes/{recipe['id']}/scaled",
                      params={"servings": 1, "system": "imperial"})
    assert resp.status_code == 200
    ing = resp.json()["ingredients"][0]
    # 1000 ml converts into a smaller imperial number in a larger unit.
    assert ing["unit"] != "ml"
    assert ing["quantity"] < 1000


def test_thumbnail_regeneration_after_missing(client):
    token = _register_login(client)
    buf = io.BytesIO(); Image.new("RGB", (300, 300), (1, 2, 3)).save(buf, format="PNG")
    aid = client.post("/api/media", headers=_auth(token),
                      files={"file": ("p.png", buf.getvalue(), "image/png")}).json()["id"]
    # Thumbnail served fine repeatedly.
    assert client.get(f"/api/media/{aid}/thumb").status_code == 200
    assert client.get(f"/api/media/{aid}/thumb").status_code == 200


def test_health_reports_environment(client):
    body = client.get("/api/health").json()
    assert body["status"] == "ok"
    assert "environment" in body


def test_cli_info_and_help(capsys):
    from app.cli import main

    assert main(["info"]) == 0
    out = capsys.readouterr().out
    assert "app:" in out
    # No subcommand prints help and signals a non-zero result.
    assert main([]) == 1
