import base64
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1]))
import app as yard
from plants import STYLES, pick_plants

JPG = "data:image/jpeg;base64," + base64.b64encode(b"\xff\xd8\xff\xe0test").decode()


class Reply:
    def __init__(self, body, status=200):
        self.body, self.status_code, self.ok = body, status, status < 400

    def json(self):
        return self.body


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    monkeypatch.delenv("APP_PASSWORD", raising=False)

    def no_network(*_a, **_k):
        raise AssertionError("tests must not call the real API")

    monkeypatch.setattr(yard.requests, "post", no_network)
    return yard.app.test_client()


@pytest.mark.parametrize("style", STYLES)
@pytest.mark.parametrize("zone", range(3, 12))
@pytest.mark.parametrize("light", ["full", "part", "shade"])
def test_picks_suit_conditions(style, zone, light):
    for p in pick_plants(style, zone, light):
        assert p["zone_min"] <= zone <= p["zone_max"] and light in p["light"]


def test_design_sends_photo_and_listed_plants(client, monkeypatch):
    sent = {}

    def post(url, **kw):
        sent.update(kw)
        return Reply({"candidates": [{"content": {"parts": [
            {"text": "ok"}, {"inlineData": {"mimeType": "image/png", "data": "QUJD"}}]}}]})

    monkeypatch.setattr(yard.requests, "post", post)
    opts = {"style": "tropical", "zone": "9", "light": "full"}
    r = client.post("/api/design", json={**opts, "photo": JPG, "notes": "fire pit"})
    assert r.json == {"image": "data:image/png;base64,QUJD"}
    text, image = sent["json"]["contents"][0]["parts"]
    assert image["inlineData"]["data"] == JPG.split(",")[1]
    assert "fire pit" in text["text"]
    for p in client.post("/api/plants", json=opts).json["plants"]:
        assert p["botanical"] in text["text"]


@pytest.mark.parametrize("change,status", [
    ({"style": "x"}, 400), ({"style": []}, 400), ({"zone": "99"}, 400), ({"zone": "a"}, 400),
    ({"light": ["full"]}, 400), ({"photo": "nope"}, 400), ({"photo": None}, 400)])
def test_bad_input(client, change, status):
    assert client.post("/api/design", json={"style": "tropical", "photo": JPG, **change}).status_code == status


def test_password_and_missing_key(client, monkeypatch):
    monkeypatch.setenv("APP_PASSWORD", "s")
    body = {"style": "xeric", "photo": JPG}
    assert client.post("/api/design", json=body).status_code == 401
    monkeypatch.delenv("GEMINI_API_KEY")
    assert client.post("/api/design", json={**body, "password": "s"}).status_code == 503


@pytest.mark.parametrize("reply,status", [(Reply({}, 429), 429), (Reply({}, 403), 502), (Reply({"candidates": []}), 502)])
def test_api_failures(client, monkeypatch, reply, status):
    monkeypatch.setattr(yard.requests, "post", lambda *a, **k: reply)
    r = client.post("/api/design", json={"style": "xeric", "photo": JPG})
    assert r.status_code == status and r.json["error"]
