"""
app/ui/omniscraper.py
---------------------
Reflex application entry point.

Run with:
    reflex run

The root layout wraps a glassmorphic sidebar (fixed, 72 px) with a main
content area that conditionally renders the active page from AppState.
"""

import reflex as rx

from app.ui.components.sidebar import sidebar

_PAGE_BG_DARK = "linear-gradient(145deg, #0a0a14 0%, #0f0c29 35%, #1a1040 65%, #0d0d1a 100%)"
_PAGE_BG_LIGHT = "linear-gradient(145deg, #f0f0ff 0%, #e8e4ff 35%, #d8d0ff 65%, #ececff 100%)"
from app.ui.pages.dashboard import dashboard_page
from app.ui.pages.jobs import jobs_page
from app.ui.pages.notes import notes_page
from app.ui.pages.search_page import search_page
from app.ui.pages.todos import todos_page
from app.ui.state import AppState

# ---------------------------------------------------------------------------
# Global page background
# ---------------------------------------------------------------------------

_PAGE_STYLE: dict = {
    "min_height": "100vh",
    "font_family": "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif",
    "-webkit-font-smoothing": "antialiased",
}


# ---------------------------------------------------------------------------
# Ambient blur blobs (depth effect behind glass panels)
# ---------------------------------------------------------------------------


def _ambient_blobs() -> rx.Component:
    """
    Fixed decorative radial gradient blobs that create the illusion of
    coloured light sources shining through frosted glass panels.
    """
    return rx.box(
        rx.box(
            position="fixed",
            width="600px",
            height="600px",
            border_radius="50%",
            background="radial-gradient(circle, rgba(99,102,241,0.12) 0%, transparent 68%)",
            top="-150px",
            right="5%",
            pointer_events="none",
            z_index="0",
        ),
        rx.box(
            position="fixed",
            width="500px",
            height="500px",
            border_radius="50%",
            background="radial-gradient(circle, rgba(168,85,247,0.10) 0%, transparent 68%)",
            bottom="5%",
            left="10%",
            pointer_events="none",
            z_index="0",
        ),
        rx.box(
            position="fixed",
            width="350px",
            height="350px",
            border_radius="50%",
            background="radial-gradient(circle, rgba(52,211,153,0.07) 0%, transparent 68%)",
            top="40%",
            left="30%",
            pointer_events="none",
            z_index="0",
        ),
        position="fixed",
        top="0",
        left="0",
        width="100%",
        height="100%",
        pointer_events="none",
        z_index="0",
    )


# ---------------------------------------------------------------------------
# Root layout
# ---------------------------------------------------------------------------


def _main_layout() -> rx.Component:
    """
    Root layout: fixed glassmorphic sidebar + dynamic main content area.

    Page routing is driven by AppState.active_page — Reflex's rx.cond
    renders only the matching page component, avoiding a full page reload.
    """
    return rx.box(
        _ambient_blobs(),

        # Fixed sidebar (z-index 200, sits on top of blobs)
        sidebar(),

        # Main content — offset left by 72 px, centred with max-width
        rx.box(
            rx.cond(AppState.active_page == "dashboard", dashboard_page(), rx.box()),
            rx.cond(AppState.active_page == "jobs",      jobs_page(),      rx.box()),
            rx.cond(AppState.active_page == "search",    search_page(),    rx.box()),
            rx.cond(AppState.active_page == "notes",     notes_page(),     rx.box()),
            rx.cond(AppState.active_page == "todos",     todos_page(),     rx.box()),
            margin_left="72px",
            min_height="100vh",
            width="calc(100vw - 72px)",
            max_width="1200px",
            margin_x="auto",
            position="relative",
            z_index="1",
        ),

        style={
            **_PAGE_STYLE,
            "background": rx.cond(AppState.is_dark_mode, _PAGE_BG_DARK, _PAGE_BG_LIGHT),
            "color": rx.cond(AppState.is_dark_mode, "white", "#1a1a1a"),
        },
        position="relative",
        on_mount=AppState.init_theme,
    )


def index() -> rx.Component:
    return _main_layout()


# ---------------------------------------------------------------------------
# Reflex app configuration
# ---------------------------------------------------------------------------

app = rx.App(
    theme=rx.theme(
        appearance="dark",
        radius="large",
        accent_color="indigo",
    ),
    stylesheets=[
        "https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap",
        "theme.css",
    ],
)

app.add_page(index, route="/", title="OmniScraper OS")
