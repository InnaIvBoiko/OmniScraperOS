"""
app/ui/components/theme_toggle.py
----------------------------------
Theme toggle switch component for the dashboard header.
"""

import reflex as rx
from app.ui.state import AppState


def theme_toggle() -> rx.Component:
    """Sun icon in dark mode (click → switch to light), moon in light mode (click → switch to dark)."""
    return rx.button(
        rx.cond(
            AppState.is_dark_mode,
            rx.icon("sun", size=16),
            rx.icon("moon", size=16),
        ),
        on_click=AppState.toggle_theme, # type: ignore
        background="var(--input-bg)",
        border="1px solid var(--input-border)",
        color="var(--text-secondary)",
        border_radius="50%",
        width="36px",
        height="36px",
        padding="0",
        cursor="pointer",
        transition="all 0.2s ease",
        _hover={"opacity": "0.75", "transform": "scale(1.08)"},
        display="flex",
        align_items="center",
        justify_content="center",
    )
