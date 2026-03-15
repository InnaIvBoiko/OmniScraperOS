# Reflex entry point.
# Reflex 0.8 expects app_name="omniscraper" → omniscraper/omniscraper.py.
# All UI logic lives in app/ui/ — imported here so Reflex picks up the app object.

from app.ui.omniscraper import app, index  # noqa: F401
