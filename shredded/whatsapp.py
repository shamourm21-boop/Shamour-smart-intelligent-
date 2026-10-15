"""WhatsApp connector — log workouts by texting the Shredded bot.

Uses the official WhatsApp Business Cloud API (Meta Graph API):
  * GET  /whatsapp/webhook  — Meta's one-time webhook verification handshake
  * POST /whatsapp/webhook  — incoming messages; each is parsed as a command
                              and answered with a WhatsApp reply

Configuration (environment variables):
  WHATSAPP_TOKEN            Access token for the Cloud API (system user token)
  WHATSAPP_PHONE_NUMBER_ID  Phone number ID of the bot's WhatsApp number
  WHATSAPP_VERIFY_TOKEN     Any secret string; enter the same one in Meta's webhook setup
  WHATSAPP_APP_SECRET       App secret, used to verify X-Hub-Signature-256 on webhooks
  WHATSAPP_ALLOWED_NUMBERS  Comma-separated phone numbers allowed to use the bot
                            (international format, digits only, e.g. 447700900123)
  WHATSAPP_API_VERSION      Graph API version (default v21.0)
"""

import hashlib
import hmac
import json
import logging
import os
import re
import urllib.error
import urllib.request
from collections import OrderedDict
from typing import Optional

from flask import Blueprint, abort, request

from . import tracker as t
from .exercises import EXERCISE_DB, fuzzy_match

log = logging.getLogger(__name__)

whatsapp_bp = Blueprint("whatsapp", __name__, url_prefix="/whatsapp")


# ── Config ────────────────────────────────────────────────────────────────────

def _env(key: str, default: str = "") -> str:
    return os.environ.get(key, default).strip()


def _digits(number: str) -> str:
    return re.sub(r"\D", "", number)


def allowed_numbers() -> set[str]:
    return {_digits(n) for n in _env("WHATSAPP_ALLOWED_NUMBERS").split(",") if _digits(n)}


# ── Cloud API client ──────────────────────────────────────────────────────────

class WhatsAppError(RuntimeError):
    pass


def send_text(to: str, body: str) -> dict:
    """Send a plain-text WhatsApp message via the Cloud API."""
    token    = _env("WHATSAPP_TOKEN")
    phone_id = _env("WHATSAPP_PHONE_NUMBER_ID")
    if not token or not phone_id:
        raise WhatsAppError("WHATSAPP_TOKEN and WHATSAPP_PHONE_NUMBER_ID must be set")

    version = _env("WHATSAPP_API_VERSION", "v21.0")
    url     = f"https://graph.facebook.com/{version}/{phone_id}/messages"
    payload = {
        "messaging_product": "whatsapp",
        "recipient_type":    "individual",
        "to":                _digits(to),
        "type":              "text",
        "text":              {"preview_url": False, "body": body[:4096]},
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read() or b"{}")
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")
        raise WhatsAppError(f"WhatsApp API error {e.code}: {detail}") from e


# ── Command parsing ───────────────────────────────────────────────────────────

HELP = """*SHREDDED bot* 💪
start [name] — start a workout
log <exercise> <set> — log a set, e.g.
  log bench 8x100   (8 reps @ 100 kg)
  log back squat 3x5@140 (3 sets of 5 @ 140 kg)
  log pull-up 10    (bodyweight)
  log plank 60s     (timed)
  add "rpe 8" or "warmup" at the end
finish [notes] — finish the workout
status — current session
today — today's planned workout
prs — personal records
weight <kg> [bf <%>] — log body weight
history — recent sessions"""

# 3x5@140 | 8x100 | 8@100 | 10 | 60s
_SETS_RE = re.compile(
    r"^(?:(?P<sets>\d+)x(?P<reps_s>\d+)@(?P<w1>\d+(?:\.\d+)?)"
    r"|(?P<reps>\d+)[x@](?P<w2>\d+(?:\.\d+)?)"
    r"|(?P<dur>\d+)s"
    r"|(?P<bw>\d+))(?:kg)?$",
    re.IGNORECASE,
)


def resolve_exercise(text: str) -> str:
    """Map free text to a known exercise name when it's unambiguous."""
    text = " ".join(text.split())
    for name in EXERCISE_DB:
        if name.lower() == text.lower():
            return name
    matches = fuzzy_match(text)
    if len(matches) == 1:
        return matches[0]
    # Prefer a name that starts with the query (e.g. "bench" → "Bench Press")
    starts = [m for m in matches if m.lower().startswith(text.lower())]
    if len(starts) == 1:
        return starts[0]
    return text.title()


def _fmt_num(x: Optional[float]) -> str:
    if x is None:
        return "-"
    return f"{x:g}"


def _cmd_start(args: str) -> str:
    if t.get_active_session():
        return "A workout is already in progress. Send *finish* first."
    program = t.get_setting("active_program")
    week    = int(t.get_setting("current_week", "1"))
    day     = int(t.get_setting("current_day",  "1"))
    prog_id = t.get_program_id(program) if program else None
    name    = args
    if not name and prog_id:
        row  = t.get_today_workout(prog_id, week, day)
        name = row["label"] if row else ""
    t.start_session(name=name, program_id=prog_id, week=week, day=day)
    return f"🔥 Workout started{': ' + name if name else ''}. Log sets with *log*."


def _cmd_log(args: str) -> str:
    session = t.get_active_session()
    if not session:
        return "No active workout. Send *start* first."

    tokens = args.split()
    rpe: Optional[float] = None
    warmup = False
    # Trailing modifiers
    while tokens:
        low = [x.lower() for x in tokens]
        if low[-1] in ("warmup", "warm-up", "wu"):
            warmup = True
            tokens.pop()
        elif len(tokens) >= 2 and low[-2] == "rpe" and re.fullmatch(r"\d+(\.\d+)?", low[-1]):
            rpe = float(tokens[-1])
            del tokens[-2:]
        else:
            break

    if len(tokens) < 2 or not (m := _SETS_RE.match(tokens[-1])):
        return "Couldn't read that set. Try: *log bench 8x100* or *log plank 60s*."

    exercise = resolve_exercise(" ".join(tokens[:-1]))
    n_sets, reps, weight, dur = 1, None, None, None
    if m["sets"]:
        n_sets, reps, weight = int(m["sets"]), int(m["reps_s"]), float(m["w1"])
    elif m["reps"]:
        reps, weight = int(m["reps"]), float(m["w2"])
    elif m["dur"]:
        dur = int(m["dur"])
    else:
        reps = int(m["bw"])
    if not 1 <= n_sets <= 20:
        return "Set count must be between 1 and 20."

    first = t.next_set_number(session["id"], exercise)
    for i in range(n_sets):
        t.log_set(session_id=session["id"], exercise=exercise, set_number=first + i,
                  reps=reps, weight_kg=weight, duration_s=dur, rpe=rpe, is_warmup=warmup)

    if dur is not None:
        what = f"{dur}s"
    elif weight is not None:
        what = f"{reps} × {_fmt_num(weight)} kg"
    else:
        what = f"{reps} reps"
    sets_label = f"sets {first}–{first + n_sets - 1}" if n_sets > 1 else f"set {first}"
    extra = (" (warm-up)" if warmup else "") + (f" @ RPE {_fmt_num(rpe)}" if rpe else "")
    reply = f"✅ {exercise} {sets_label}: {what}{extra}"
    if weight and reps and not warmup:
        reply += f"\nEst. 1RM: {round(weight * (1 + reps / 30), 1):g} kg"
    return reply


def _cmd_finish(args: str) -> str:
    session = t.get_active_session()
    if not session:
        return "No active workout to finish."
    t.finish_session(session["id"], args)
    t.advance_program_day(session.get("program_id"))
    sets   = t.get_sets_for_session(session["id"])
    work   = [s for s in sets if not s["is_warmup"]]
    volume = sum((s["weight_kg"] or 0) * (s["reps"] or 0) for s in work)
    exs    = len({s["exercise"] for s in sets})
    return (f"🏁 Workout done! {len(work)} working sets across {exs} exercises, "
            f"{volume:,.0f} kg total volume.")


def _cmd_status(_: str) -> str:
    session = t.get_active_session()
    if not session:
        return "No active workout. Send *start* to begin."
    sets = t.get_sets_for_session(session["id"])
    lines = [f"*{session['name'] or 'Workout'}* — started {session['started_at'][11:16]} UTC"]
    grouped: dict[str, list] = {}
    for s in sets:
        grouped.setdefault(s["exercise"], []).append(s)
    for ex, ex_sets in grouped.items():
        parts = []
        for s in ex_sets:
            if s["duration_s"]:
                parts.append(f"{s['duration_s']}s")
            elif s["weight_kg"]:
                parts.append(f"{s['reps']}×{_fmt_num(s['weight_kg'])}")
            else:
                parts.append(str(s["reps"]))
        lines.append(f"• {ex}: {', '.join(parts)}")
    if not sets:
        lines.append("No sets logged yet.")
    return "\n".join(lines)


def _cmd_today(_: str) -> str:
    program = t.get_setting("active_program")
    if not program:
        return "No active program. Set one in the app or CLI first."
    week    = int(t.get_setting("current_week", "1"))
    day     = int(t.get_setting("current_day",  "1"))
    prog_id = t.get_program_id(program)
    row     = t.get_today_workout(prog_id, week, day) if prog_id else None
    if not row:
        return f"Nothing scheduled for week {week}, day {day}."
    lines = [f"*{row['label']}* — week {week}, day {day}"]
    for ex in json.loads(row["exercises"]):
        line = f"• {ex['name']}: {ex['sets']} × {ex['reps']}"
        if ex.get("rest_s"):
            line += f" (rest {ex['rest_s']}s)"
        lines.append(line)
    return "\n".join(lines)


def _cmd_prs(_: str) -> str:
    records = t.get_prs()
    if not records:
        return "No personal records yet — go lift something heavy."
    lines = ["🏆 *Personal records*"]
    for r in records[:15]:
        if r["weight_kg"]:
            lines.append(f"• {r['exercise']}: {r['reps']} × {_fmt_num(r['weight_kg'])} kg "
                         f"(1RM ≈ {r['estimated_1rm']:.1f})")
        elif r["duration_s"]:
            lines.append(f"• {r['exercise']}: {r['duration_s']}s")
        else:
            lines.append(f"• {r['exercise']}: {r['reps']} reps")
    return "\n".join(lines)


def _cmd_weight(args: str) -> str:
    m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*(?:kg)?(?:\s+bf\s*(\d+(?:\.\d+)?)\s*%?)?", args.strip(), re.I)
    if not m:
        return "Usage: *weight 85.5* or *weight 85.5 bf 18*"
    weight = float(m[1])
    bf     = float(m[2]) if m[2] else None
    t.log_body_stat(weight_kg=weight, body_fat_pct=bf, notes="via WhatsApp")
    return f"⚖️ Logged {weight:g} kg" + (f", {bf:g}% body fat" if bf is not None else "") + "."


def _cmd_history(_: str) -> str:
    sessions = t.list_sessions(limit=5)
    if not sessions:
        return "No finished workouts yet."
    lines = ["📅 *Recent workouts*"]
    for s in sessions:
        lines.append(f"• {s['started_at'][:10]} {s['name'] or 'Workout'} — "
                     f"{s['set_count']} sets, {(s['volume'] or 0):,.0f} kg")
    return "\n".join(lines)


COMMANDS = {
    "help":    lambda _: HELP,
    "start":   _cmd_start,
    "log":     _cmd_log,
    "finish":  _cmd_finish,
    "done":    _cmd_finish,
    "status":  _cmd_status,
    "today":   _cmd_today,
    "prs":     _cmd_prs,
    "weight":  _cmd_weight,
    "history": _cmd_history,
}


def handle_command(text: str) -> str:
    """Turn one incoming message into a reply. Never raises."""
    text = text.strip()
    if not text:
        return HELP
    cmd, _, args = text.partition(" ")
    handler = COMMANDS.get(cmd.lower())
    if not handler:
        return f"Unknown command “{cmd}”. Send *help* for the list."
    try:
        return handler(args.strip())
    except Exception:
        log.exception("WhatsApp command failed: %r", text)
        return "Something went wrong handling that — please try again."


# ── Webhook ───────────────────────────────────────────────────────────────────

# Meta retries deliveries it thinks failed; remember recent IDs so a retry
# doesn't log the same set twice.
_seen_ids: "OrderedDict[str, None]" = OrderedDict()
_SEEN_MAX = 500


def _already_seen(msg_id: str) -> bool:
    if msg_id in _seen_ids:
        return True
    _seen_ids[msg_id] = None
    while len(_seen_ids) > _SEEN_MAX:
        _seen_ids.popitem(last=False)
    return False


def _signature_ok(raw: bytes, header: str) -> bool:
    secret = _env("WHATSAPP_APP_SECRET")
    if not secret or not header.startswith("sha256="):
        return False
    expected = hmac.new(secret.encode(), raw, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, header.removeprefix("sha256="))


@whatsapp_bp.get("/webhook")
def verify_webhook():
    token = _env("WHATSAPP_VERIFY_TOKEN")
    if (request.args.get("hub.mode") == "subscribe" and token
            and hmac.compare_digest(request.args.get("hub.verify_token", ""), token)):
        return request.args.get("hub.challenge", ""), 200
    abort(403)


@whatsapp_bp.post("/webhook")
def receive_webhook():
    raw = request.get_data()
    if not _signature_ok(raw, request.headers.get("X-Hub-Signature-256", "")):
        abort(403)

    try:
        payload = json.loads(raw)
    except ValueError:
        abort(400)

    allowed = allowed_numbers()
    for entry in payload.get("entry", []):
        for change in entry.get("changes", []):
            for msg in change.get("value", {}).get("messages", []):
                sender = _digits(msg.get("from", ""))
                if sender not in allowed:
                    log.warning("Ignoring WhatsApp message from non-allowed number %s", sender)
                    continue
                if _already_seen(msg.get("id", "")):
                    continue
                if msg.get("type") == "text":
                    reply = handle_command(msg.get("text", {}).get("body", ""))
                else:
                    reply = "I only understand text messages. Send *help* for commands."
                try:
                    send_text(sender, reply)
                except WhatsAppError:
                    log.exception("Failed to send WhatsApp reply")

    # Always 200 so Meta doesn't keep retrying.
    return "", 200
