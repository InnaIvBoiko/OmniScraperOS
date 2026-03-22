"""
omniscraper package
-------------------
Reflex application entry point package for OmniScraper OS.

This package exists to satisfy Reflex 0.8+ requirements where the
app entry point must be at <app_name>/<app_name>.py, with app_name
defined in rxconfig.py.

The actual implementation is in app/ui/ for better code organization.
This package simply re-exports the necessary components for Reflex
to discover and serve the application.

Files:
- omniscraper.py: Re-exports app and index from app.ui.omniscraper

This structure allows maintaining a clean architecture while
conforming to Reflex framework conventions.
"""

# Make omniscraper a Python package for Reflex
