"""
app/ui/pages/dashboard.py
--------------------------
Dashboard overview page.
"""

import reflex as rx

from app.ui.components.job_card import job_card
from app.ui.components.todo_item import todo_item
from app.ui.components.theme_toggle import theme_toggle
from app.ui.state import AppState

_STAT_CARD_STYLE: dict = {
    "background": "var(--card-bg)",
    "backdrop_filter": "blur(16px)",
    "border": "1px solid var(--card-border)",
    "border_radius": "20px",
    "padding": "22px 24px",
    "flex": "1",
    "transition": "all 0.2s ease",
}


def _stat_card(label: str, value, icon: str, accent: str, page: str) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.box(
                rx.icon(icon, size=19, color=accent),
                background="rgba(99,102,241,0.10)",
                padding="10px",
                border_radius="12px",
                display="inline-flex",
            ),
            rx.text(
                value,
                font_size="34px",
                font_weight="800",
                color="var(--text-primary)",
                margin_top="10px",
                line_height="1",
            ),
            rx.text(label, font_size="13px", color="var(--text-muted)", font_weight="500"),
            align="start",
            spacing="1",
        ),
        style={
            **_STAT_CARD_STYLE,
            "cursor": "pointer",
            "_hover": {
                "border_color": "rgba(99,102,241,0.45)",
                "transform": "translateY(-2px)",
                "box_shadow": "0 8px 24px rgba(0,0,0,0.25)",
            },
        },
        on_click=AppState.navigate(page),  # type: ignore[arg-type]
    )


def _panel(title: str, content: rx.Component, flex: str = "1") -> rx.Component:
    return rx.vstack(
        rx.text(
            title,
            font_size="14px",
            font_weight="700",
            color="var(--text-muted)",
            letter_spacing="0.04em",
            text_transform="uppercase",
            margin_bottom="10px",
        ),
        content,
        background="var(--panel-bg)",
        border="1px solid var(--panel-border)",
        border_radius="22px",
        padding="20px",
        flex=flex,
        min_width="0",
        align="start",
        max_height="460px",
        overflow_y="auto",
    )


def dashboard_page() -> rx.Component:
    return rx.vstack(
        rx.hstack(
            rx.vstack(
                rx.text("Dashboard", font_size="26px", font_weight="800", color="var(--text-primary)", line_height="1"),
                rx.text("Your job search command center", font_size="14px", color="var(--text-muted)"),
                align="start",
                spacing="1",
            ),
            theme_toggle(),
            justify="between",
            align="center",
            width="100%",
            margin_bottom="22px",
        ),
        rx.hstack(
            _stat_card("Saved Jobs", AppState.jobs.length(), "briefcase", "#818cf8", "jobs"),  # type: ignore[attr-defined]
            _stat_card("Open Tasks", AppState.active_todos.length(), "list-checks", "#34d399", "todos"),  # type: ignore[attr-defined]
            _stat_card("Notes", AppState.notes.length(), "notebook-pen", "#f472b6", "notes"),  # type: ignore[attr-defined]
            spacing="4",
            width="100%",
        ),
        rx.hstack(
            _panel("Recent Jobs", rx.vstack(rx.foreach(AppState.jobs, job_card), spacing="3", width="100%"), flex="1.4"),
            _panel("To-Do", rx.vstack(rx.foreach(AppState.active_todos, todo_item), spacing="2", width="100%"), flex="1"),  # type: ignore[attr-defined]
            spacing="4",
            width="100%",
            align="start",
        ),
        width="100%",
        spacing="5",
        padding="32px 36px",
        on_mount=[AppState.load_jobs, AppState.load_todos, AppState.load_notes],  # type: ignore[arg-type]
    )
