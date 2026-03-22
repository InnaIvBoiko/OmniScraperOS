"""
omniscraper/omniscraper.py
--------------------------
Reflex framework entry point for OmniScraper OS.

This file re-exports the main app and index route from the UI module.
Reflex 0.8+ expects the entry point to be at <app_name>/<app_name>.py,
where app_name is defined in rxconfig.py.

The actual UI logic lives in app/ui/ for better organization.
All state management, components, and page routing are handled there.

Usage:
    reflex run --frontend-port 3000 --backend-port 8000
"""

# Reflex entry point.
# Reflex 0.8 expects app_name="omniscraper" → omniscraper/omniscraper.py.
# All UI logic lives in app/ui/ — imported here so Reflex picks up the app object.

from app.ui.omniscraper import app, index  # noqa: F401
