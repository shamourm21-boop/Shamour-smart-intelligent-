"""Yard Vision: upload a yard photo, get an AI redesign and a plant list."""

import base64
import binascii
import hmac
import os

import requests
from flask import Flask, jsonify, render_template, request

try:
    from .plants import STYLES, pick_plants
except ImportError:  # run directly: python landscape/app.py
    from plants import STYLES, pick_plants

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 12 * 1024 * 1024

API_URL = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"
DEFAULT_MODEL = "gemini-3.1-flash-image"
LIGHTS = {"full": "full sun", "part": "part shade", "shade": "full shade"}


class DesignError(Exception):
    def __init__(self, message, status=502):
        super().__init__(message)
        self.status = status


def build_prompt(style, plants, light, notes):
    names = "; ".join(f"{p['name']} ({p['botanical']})" for p in plants)
    prompt = (
        f"Edit this photo of a real yard into a photorealistic landscaping makeover: {STYLES[style]['look']}. "
        "Keep the same camera angle, house, windows, doors, driveway, fences, property lines and "
        "neighbouring buildings exactly as they are. Change only the planting, ground surfaces and "
        "garden features. Keep doors, paths and driveways clear, and keep it realistic to build. "
        f"Use only these new plants, drawn accurately at a believable size: {names}. "
        "Do not add text, labels, watermarks or people."
    )
    if light:
        prompt += f" The yard gets {LIGHTS[light]}."
    if notes:
        prompt += f" Homeowner's requests: {notes}"
    return prompt


def generate_image(prompt, mime, data_b64):
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise DesignError("AI pictures are not switched on yet: add a GEMINI_API_KEY (see README).", 503)
    model = os.environ.get("GEMINI_IMAGE_MODEL", DEFAULT_MODEL)
    try:
        response = requests.post(
            API_URL.format(model),
            headers={"x-goog-api-key": key},
            json={
                "contents": [{"role": "user", "parts": [
                    {"text": prompt},
                    {"inlineData": {"mimeType": mime, "data": data_b64}},
                ]}],
                "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]},
            },
            timeout=150,
        )
        body = response.json()
    except (requests.RequestException, ValueError) as exc:
        app.logger.error("Image request failed: %s", type(exc).__name__)
        raise DesignError("Could not reach the AI picture service. Please try again.") from exc
    if not response.ok:
        app.logger.error("Image API %s: %s", response.status_code, body)
        if response.status_code == 429:
            raise DesignError("The AI picture limit was reached. Wait a bit, or check billing on your Google key.", 429)
        if response.status_code in (400, 401, 403, 404):
            raise DesignError("The AI service rejected the request. Check the API key, billing and model name.")
        raise DesignError("The AI picture service had a problem. Please try again.")
    for candidate in body.get("candidates", []):
        for part in candidate.get("content", {}).get("parts", []):
            image = part.get("inlineData")
            if image and not part.get("thought"):
                return f"data:{image['mimeType']};base64,{image['data']}"
    raise DesignError("The AI did not return a picture for this photo. Try another photo or change your notes.")


def parse_photo(value):
    """Validate a data URL and return (mime type, base64 data)."""
    header, _, data = value.partition(",") if isinstance(value, str) else ("", "", "")
    try:
        raw = base64.b64decode(data, validate=True)
    except (binascii.Error, ValueError):
        raw = b""
    for mime, magic in (("image/jpeg", b"\xff\xd8\xff"), ("image/png", b"\x89PNG\r\n")):
        if header == f"data:{mime};base64" and raw.startswith(magic):
            return mime, data
    raise DesignError("Please add a JPG or PNG photo of your yard.", 400)


@app.get("/")
def index():
    styles = {k: {f: s[f] for f in ("name", "emoji", "blurb")} for k, s in STYLES.items()}
    return render_template("index.html", styles=styles, needs_password=bool(os.environ.get("APP_PASSWORD")),
                           ai_ready=bool(os.environ.get("GEMINI_API_KEY")))


def parse_options(body):
    style, zone, light = body.get("style"), body.get("zone"), body.get("light") or None
    if not isinstance(style, str) or style not in STYLES:
        raise DesignError("Pick a landscape style.", 400)
    if light is not None and (not isinstance(light, str) or light not in LIGHTS):
        raise DesignError("Unknown light setting.", 400)
    try:
        zone = int(zone) if zone else None
    except (TypeError, ValueError):
        zone = -1
    if zone is not None and not 3 <= zone <= 11:
        raise DesignError("Zone must be between 3 and 11.", 400)
    return style, zone, light


def json_body():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        raise DesignError("Invalid request.", 400)
    return body


@app.post("/api/plants")
def plants():
    style, zone, light = parse_options(json_body())
    return jsonify(plants=pick_plants(style, zone, light))


@app.post("/api/design")
def design():
    body = json_body()
    password = os.environ.get("APP_PASSWORD")
    if password and not hmac.compare_digest(str(body.get("password", "")).encode(), password.encode()):
        raise DesignError("Wrong password.", 401)
    style, zone, light = parse_options(body)
    mime, data = parse_photo(body.get("photo"))
    chosen = pick_plants(style, zone, light)
    if not chosen:
        raise DesignError("No plants in this style suit that climate and light. Try another style.", 422)
    notes = str(body.get("notes") or "").strip()[:500]
    return jsonify(image=generate_image(build_prompt(style, chosen, light, notes), mime, data))


@app.errorhandler(DesignError)
def design_error(exc):
    return jsonify(error=str(exc)), exc.status


@app.errorhandler(413)
def too_large(_exc):
    return jsonify(error="That photo is too large."), 413


if __name__ == "__main__":
    app.run(host=os.environ.get("HOST", "127.0.0.1"), port=int(os.environ.get("PORT", 5001)))
