"""Tests for the WhatsApp connector (no network calls)."""

import hashlib
import hmac
import json
import os
import sys
import tempfile
from pathlib import Path

os.environ["SHREDDED_DB"] = str(Path(tempfile.mkdtemp()) / "test.db")
os.environ["WHATSAPP_APP_SECRET"] = "s3cret"
os.environ["WHATSAPP_VERIFY_TOKEN"] = "verify-me"
os.environ["WHATSAPP_ALLOWED_NUMBERS"] = "+44 7700 900123"
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest

import app as webapp
from shredded import tracker as t
from shredded import whatsapp as wa


@pytest.fixture(autouse=True)
def clean_db():
    with t.get_conn() as conn:
        conn.execute("DELETE FROM sets")
        conn.execute("DELETE FROM sessions")
        conn.execute("DELETE FROM body_stats")
    wa._seen_ids.clear()


@pytest.fixture
def sent(monkeypatch):
    out = []
    monkeypatch.setattr(wa, "send_text", lambda to, body: out.append((to, body)))
    return out


def _post(client, payload, secret="s3cret"):
    raw = json.dumps(payload).encode()
    sig = "sha256=" + hmac.new(secret.encode(), raw, hashlib.sha256).hexdigest()
    return client.post("/whatsapp/webhook", data=raw,
                       headers={"X-Hub-Signature-256": sig, "Content-Type": "application/json"})


def _msg(text, sender="447700900123", msg_id="wamid.1"):
    return {"entry": [{"changes": [{"value": {"messages": [
        {"from": sender, "id": msg_id, "type": "text", "text": {"body": text}}]}}]}]}


def test_verify_handshake():
    c = webapp.app.test_client()
    ok = c.get("/whatsapp/webhook?hub.mode=subscribe&hub.verify_token=verify-me&hub.challenge=42")
    assert ok.status_code == 200 and ok.data == b"42"
    bad = c.get("/whatsapp/webhook?hub.mode=subscribe&hub.verify_token=nope&hub.challenge=42")
    assert bad.status_code == 403


def test_rejects_bad_signature(sent):
    c = webapp.app.test_client()
    assert _post(c, _msg("help"), secret="wrong").status_code == 403
    assert sent == []


def test_ignores_unknown_sender(sent):
    c = webapp.app.test_client()
    assert _post(c, _msg("start", sender="15550001111")).status_code == 200
    assert sent == []
    assert t.get_active_session() is None


def test_full_workout_flow(sent):
    c = webapp.app.test_client()
    _post(c, _msg("start Push day", msg_id="a"))
    _post(c, _msg("log bench 3x8@100", msg_id="b"))
    _post(c, _msg("log bench 3x8@100", msg_id="b"))  # retry → ignored
    _post(c, _msg("log plank 60s", msg_id="c"))
    _post(c, _msg("finish felt strong", msg_id="d"))
    assert len(sent) == 4
    assert sent[0][0] == "447700900123"
    assert "Bench Press sets 1–3: 8 × 100 kg" in sent[1][1]
    assert "Plank set 1: 60s" in sent[2][1]
    assert "4 working sets" in sent[3][1]
    assert "2,400 kg" in sent[3][1]


def test_log_variants():
    t.start_session(name="x")
    assert "Pull-Up set 1: 10 reps" in wa.handle_command("log pull-up 10")
    r = wa.handle_command("log squat 5x140 rpe 8")
    assert "Back Squat" not in r  # ambiguous "squat" → kept as typed
    assert "5 × 140 kg @ RPE 8" in r
    assert "(warm-up)" in wa.handle_command("log back squat 5x60 warmup")
    assert "Couldn't read" in wa.handle_command("log bench heavy")


def test_weight_and_unknown():
    assert "85.5 kg, 18% body fat" in wa.handle_command("weight 85.5 bf 18")
    assert t.get_body_stats(limit=1)[0]["weight_kg"] == 85.5
    assert "Unknown command" in wa.handle_command("dance")
    assert "No active workout" in wa.handle_command("log bench 8x100")
