# Yard Vision

Upload a yard photo, choose up to three styles, and get an AI picture of each
makeover plus a plant list filtered by climate zone and sunlight. The AI is told
to draw only the plants on the list.

Styles: Tropical, Xeric/Xeriscape, Mediterranean, Japanese/Zen, Modern, Cottage,
Natural/pollinator.

## Run it

```bash
pip install -r landscape/requirements.txt
export GEMINI_API_KEY=your-key      # create one in Google AI Studio
python landscape/app.py             # open http://localhost:5001
```

Without a key, only the plant lists work. Image generation may need billing
enabled on the key; Google charges per picture.

## Put it online

On a Python web host, set the environment variables below and use:

```bash
gunicorn --chdir landscape --timeout 180 --threads 8 --bind 0.0.0.0:$PORT app:app
```

| Variable | Purpose |
|---|---|
| `GEMINI_API_KEY` | Turns on AI pictures. Keep it secret; never commit it |
| `APP_PASSWORD` | Set this on any public site, or strangers can spend your AI credit |
| `GEMINI_IMAGE_MODEL` | Optional; defaults to `gemini-3.1-flash-image` |

Photos go to Google to make the picture. This app does not store them.

## Test

`pip install pytest && pytest landscape/tests`

Plant data lives in `plants.py`. AI pictures are concepts, not construction plans.
