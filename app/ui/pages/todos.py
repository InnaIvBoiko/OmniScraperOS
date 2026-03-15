"""
app/ui/pages/todos.py
----------------------
To-Do list page with inline add form, priority selector, and item list.
"""

import reflex as rx

from app.ui.components.todo_item import todo_item
from app.ui.state import AppState

_INPUT: dict = {
    "background": "var(--input-bg)",
    "border": "1px solid var(--input-border)",
    "border_radius": "10px",
    "color": "var(--input-color)",
    "font_size": "14px",
    "_placeholder": {"color": "var(--text-dim)"},
    "_focus": {"border_color": "rgba(52,211,153,0.55)", "outline": "none", "box_shadow": "0 0 0 3px rgba(52,211,153,0.10)"},
}

_SELECT: dict = {
    "background": "var(--input-bg)",
    "border": "1px solid var(--input-border)",
    "border_radius": "10px",
    "color": "var(--input-color)",
    "font_size": "13px",
    "font_weight": "600",
    "cursor": "pointer",
}

# Priority config: (label, value, bg, color, active_bg, active_border)
_PRIORITIES = [
    ("LOW",      "low",      "rgba(34,197,94,0.12)",  "#86efac", "rgba(34,197,94,0.30)",  "rgba(34,197,94,0.60)"),
    ("MEDIUM",   "medium",   "rgba(251,191,36,0.12)", "#fde68a", "rgba(251,191,36,0.30)", "rgba(251,191,36,0.60)"),
    ("HIGH",     "high",     "rgba(249,115,22,0.12)", "#fdba74", "rgba(249,115,22,0.30)", "rgba(249,115,22,0.60)"),
    ("CRITICAL", "critical", "rgba(239,68,68,0.12)",  "#fca5a5", "rgba(239,68,68,0.30)",  "rgba(239,68,68,0.60)"),
]


def _filter_badge(label: str, value: str, bg: str, color: str, active_bg: str, active_border: str) -> rx.Component:
    is_active = AppState.todo_priority_filter == value
    return rx.box(
        rx.text(label, font_size="9px", font_weight="800", letter_spacing="0.07em"),
        background=rx.cond(is_active, active_bg, bg),
        color=color,
        border=rx.cond(
            is_active,
            f"1px solid {active_border}",
            "1px solid transparent",
        ),
        border_radius="5px",
        padding_x="9px",
        padding_y="3px",
        cursor="pointer",
        transition="all 0.15s ease",
        _hover={"background": active_bg, "border": f"1px solid {active_border}"},
        on_click=AppState.set_todo_filter(value),  # type: ignore[arg-type]
    )


def todos_page() -> rx.Component:
    return rx.vstack(
        rx.vstack(
            rx.text("To-Do List", font_size="26px", font_weight="800", color="var(--text-primary)", line_height="1"),
            rx.text("Stay organised · Low / Medium / High / Critical priorities", font_size="14px", color="var(--text-muted)"),
            align="start",
            spacing="1",
            margin_bottom="22px",
        ),
        rx.box(
            rx.hstack(
                rx.input(
                    placeholder="Add a new task...",
                    value=AppState.new_todo_task,
                    on_change=AppState.set_new_todo_task, # pyright: ignore[reportArgumentType]
                    style=_INPUT,
                    flex="1",
                    height="42px",
                ),
                rx.select(
                    ["low", "medium", "high", "critical"],
                    value=AppState.new_todo_priority,
                    on_change=AppState.set_new_todo_priority, # pyright: ignore[reportArgumentType]
                    style=_SELECT,
                    width="150px",
                    height="42px",
                ),
                rx.button(
                    rx.hstack(rx.icon("plus", size=15), rx.text("Add")),
                    on_click=AppState.create_todo, # pyright: ignore[reportArgumentType]
                    background="linear-gradient(135deg, #34d399, #059669)",
                    color="white",
                    border_radius="10px",
                    font_weight="600",
                    font_size="14px",
                    height="42px",
                    padding_x="20px",
                    _hover={"opacity": "0.86", "transform": "translateY(-1px)"},
                    transition="all 0.18s ease",
                ),
                spacing="3",
                width="100%",
            ),
            background="var(--panel-bg)",
            border="1px solid var(--panel-border)",
            border_radius="20px",
            padding="18px 20px",
            width="100%",
        ),

        # Filter badges — cliccabili, click di nuovo per resettare
        rx.hstack(
            rx.text("Filter:", font_size="11px", color="var(--text-dim)", font_weight="600"),
            *[_filter_badge(lbl, val, bg, col, abg, ab) for lbl, val, bg, col, abg, ab in _PRIORITIES],
            rx.cond(
                AppState.todo_priority_filter != "",
                rx.box(
                    rx.text("✕ all", font_size="9px", font_weight="700"),
                    background="var(--input-bg)",
                    color="var(--text-muted)",
                    border="1px solid var(--input-border)",
                    border_radius="5px",
                    padding_x="8px",
                    padding_y="3px",
                    cursor="pointer",
                    _hover={"opacity": "0.75"},
                    on_click=AppState.set_todo_filter(""),  # type: ignore[arg-type]
                ),
                rx.box(),
            ),
            spacing="2",
            align="center",
        ),

        rx.vstack(
            rx.foreach(AppState.filtered_todos, todo_item),  # type: ignore[attr-defined]
            width="100%",
            spacing="2",
        ),
        width="100%",
        spacing="4",
        padding="32px 36px",
        on_mount=AppState.load_todos, # pyright: ignore[reportArgumentType]
    )
