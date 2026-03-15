"""
app/ui/components/sidebar.py
-----------------------------
Apple Dock-style persistent sidebar with glassmorphism styling.

Design: frosted glass panel fixed to the left edge, 72 px wide.
Each nav item is a pill icon button with a tooltip revealing its label.
"""

import reflex as rx

from app.ui.state import AppState

# ---------------------------------------------------------------------------
# Style tokens
# ---------------------------------------------------------------------------

SIDEBAR_STYLE: dict = {
    "background": "rgba(15, 15, 25, 0.55)",
    "backdrop_filter": "blur(24px) saturate(180%)",
    "-webkit-backdrop-filter": "blur(24px) saturate(180%)",
    "border_right": "1px solid rgba(255, 255, 255, 0.08)",
    "height": "100vh",
    "position": "fixed",
    "left": "0",
    "top": "0",
    "z_index": "200",
    "display": "flex",
    "flex_direction": "column",
    "align_items": "center",
    "padding": "20px 0 24px",
    "box_shadow": "4px 0 30px rgba(0, 0, 0, 0.35)",
    "width": "72px",
}

_NAV_BASE: dict = {
    "width": "46px",
    "height": "46px",
    "border_radius": "14px",
    "display": "flex",
    "align_items": "center",
    "justify_content": "center",
    "cursor": "pointer",
    "margin": "3px 0",
    "transition": "all 0.2s cubic-bezier(0.34, 1.56, 0.64, 1)",
    "color": "var(--text-muted)",
}

NAV_ITEM_STYLE: dict = {
    **_NAV_BASE,
    "_hover": {
        "background": "rgba(255, 255, 255, 0.10)",
        "color": "var(--text-primary)",
        "transform": "scale(1.08)",
    },
}

NAV_ITEM_ACTIVE_STYLE: dict = {
    **_NAV_BASE,
    "background": "linear-gradient(145deg, rgba(99,102,241,0.85), rgba(168,85,247,0.75))",
    "color": "white",
    "box_shadow": "0 4px 20px rgba(99, 102, 241, 0.45), inset 0 1px 0 rgba(255,255,255,0.15)",
}


# ---------------------------------------------------------------------------
# Component helpers
# ---------------------------------------------------------------------------


def _nav_item(icon: str, label: str, page: str) -> rx.Component:
    """Single nav button with tooltip. on_click is on the outer tooltip so it
    always fires regardless of inner element hit-testing."""
    return rx.tooltip(
        rx.box(
            rx.icon(icon, size=20),
            style=rx.cond(
                AppState.active_page == page,
                NAV_ITEM_ACTIVE_STYLE,
                NAV_ITEM_STYLE,
            ),
            # Assicuriamo che l'icona sia perfettamente centrata
            display="flex",
            align_items="center",
            justify_content="center",
            on_click=AppState.navigate(page),  # type: ignore[arg-type]
        ),
        content=label,
        side="right",
        delay_duration=300,
    )


def sidebar() -> rx.Component:
    """
    Renders the persistent Apple Dock-style glassmorphic sidebar.
    Fixed on the left; main content is offset by margin_left='72px'.
    """
    return rx.box(
        # ---- App logo pill ----
        rx.box(
            rx.text("OS", font_size="15px", font_weight="800", color="white", letter_spacing="-0.02em"),
            width="46px",
            height="46px",
            border_radius="14px",
            background="linear-gradient(145deg, #6366f1, #a855f7)",
            display="flex",
            align_items="center",
            justify_content="center",
            margin_bottom="12px",
            box_shadow="0 4px 20px rgba(99,102,241,0.55), inset 0 1px 0 rgba(255,255,255,0.2)",
            flex_shrink="0",
        ),

        rx.divider(border_color="rgba(255,255,255,0.07)", width="36px", margin_y="6px"),

        # ---- Primary navigation ----
        _nav_item("layout-dashboard", "Dashboard", "dashboard"),
        _nav_item("briefcase", "Jobs", "jobs"),
        _nav_item("search", "Research", "search"),
        _nav_item("notebook-pen", "Notes", "notes"),
        _nav_item("list-checks", "To-Do", "todos"),

        rx.spacer(),

        # ---- Bottom utility ----
        rx.divider(border_color="rgba(255,255,255,0.07)", width="36px", margin_y="6px"),

        # Dark/light toggle
        rx.box(
            rx.tooltip(
                rx.box(
                    rx.cond(
                        AppState.is_dark_mode,
                        rx.icon("sun", size=20),
                        rx.icon("moon", size=20),
                    ),
                    style=NAV_ITEM_STYLE,
                ),
                content=rx.cond(AppState.is_dark_mode, "Switch to Light", "Switch to Dark"),
                side="right",
                delay_duration=300,
            ),
            display="flex",
            justify_content="center",
            align_items="center",
            width="100%",
            on_click=AppState.toggle_theme,  # type: ignore[arg-type]
            cursor="pointer",
        ),

        _nav_item("settings-2", "Settings", "settings"),

        style=SIDEBAR_STYLE,
    )
