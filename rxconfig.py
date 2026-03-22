"""
rxconfig.py
-----------
Reflex framework configuration for OmniScraper OS.

This file defines the basic Reflex app configuration including:
- App name: Used for URL routing and internal identification
- Frontend runs on port 3000 (default)
- Backend WebSocket runs on port 8000 (default)
- FastAPI backend runs separately on port 8001
"""

import reflex as rx
from reflex.plugins.sitemap import SitemapPlugin

config = rx.Config(
    app_name="omniscraper",
    plugins=[SitemapPlugin()],
)
