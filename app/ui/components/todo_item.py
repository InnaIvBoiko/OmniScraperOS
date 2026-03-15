"""
app/ui/components/todo_item.py
-------------------------------
To-Do list item with inline edit, delete, and priority chip.
Completed items are visually dimmed and shown at the bottom via filtered_todos sort.
"""

import reflex as rx

from app.ui.state import AppState, Todo

_PRIORITY_STYLES: dict = {
    "low":      {"background": "rgba(34,197,94,0.14)",   "color": "#86efac"},
    "medium":   {"background": "rgba(251,191,36,0.14)",  "color": "#fde68a"},
    "high":     {"background": "rgba(249,115,22,0.14)",  "color": "#fdba74"},
    "critical": {"background": "rgba(239,68,68,0.14)",   "color": "#fca5a5"},
}

_INPUT: dict = {
    "background": "var(--input-bg)",
    "border": "1px solid var(--input-border)",
    "border_radius": "8px",
    "color": "var(--input-color)",
    "font_size": "13px",
    "_focus": {"border_color": "rgba(99,102,241,0.55)", "outline": "none"},
}

_SELECT: dict = {
    **_INPUT,
    "font_weight": "600",
    "cursor": "pointer",
    "height": "32px",
}


def _priority_chip(priority: str) -> rx.Component:
    return rx.badge(
        priority.upper(),
        border_radius="6px",
        font_size="9px",
        font_weight="800",
        letter_spacing="0.09em",
        padding_x="8px",
        padding_y="3px",
        background=rx.cond(
            priority == "critical", _PRIORITY_STYLES["critical"]["background"],
            rx.cond(priority == "high", _PRIORITY_STYLES["high"]["background"],
            rx.cond(priority == "medium", _PRIORITY_STYLES["medium"]["background"],
            _PRIORITY_STYLES["low"]["background"])),
        ),
        color=rx.cond(
            priority == "critical", _PRIORITY_STYLES["critical"]["color"],
            rx.cond(priority == "high", _PRIORITY_STYLES["high"]["color"],
            rx.cond(priority == "medium", _PRIORITY_STYLES["medium"]["color"],
            _PRIORITY_STYLES["low"]["color"])),
        ),
    )


def todo_item(todo: Todo) -> rx.Component:
    is_editing = AppState.editing_todo_id == todo.id

    # ---- Edit form (only for incomplete todos) ----
    edit_form = rx.hstack(
        rx.input(
            value=AppState.editing_todo_task,
            on_change=AppState.set_editing_todo_task,
            style=_INPUT,
            flex="1",
            height="32px",
        ),
        rx.select(
            ["low", "medium", "high", "critical"],
            value=AppState.editing_todo_priority,
            on_change=AppState.set_editing_todo_priority,
            style=_SELECT,
            width="110px",
        ),
        rx.button(
            rx.icon("check", size=13),
            on_click=AppState.save_edit_todo,
            background="rgba(99,102,241,0.25)",
            color="#a5b4fc",
            border="1px solid rgba(99,102,241,0.35)",
            border_radius="7px",
            padding="0 10px",
            height="32px",
            _hover={"background": "rgba(99,102,241,0.4)"},
        ),
        rx.button(
            rx.icon("x", size=13),
            on_click=AppState.cancel_edit_todo,
            background="var(--input-bg)",
            color="var(--text-muted)",
            border="1px solid var(--input-border)",
            border_radius="7px",
            padding="0 10px",
            height="32px",
            _hover={"opacity": "0.7"},
        ),
        width="100%",
        spacing="2",
        align="center",
    )

    # ---- Normal row ----
    normal_row = rx.hstack(
        rx.checkbox(
            checked=todo.is_completed,
            on_change=lambda _: AppState.complete_todo(todo.id),
            color_scheme="indigo",
            size="2",
        ),
        rx.vstack(
            rx.text(
                todo.task,
                font_size="14px",
                font_weight="500",
                color=rx.cond(todo.is_completed, "var(--text-dim)", "var(--text-primary)"),
                text_decoration=rx.cond(todo.is_completed, "line-through", "none"),
                line_height="1.4",
            ),
            rx.cond(
                todo.deadline != "",
                rx.hstack(
                    rx.icon("calendar-clock", size=11, color="var(--text-dim)"),
                    rx.text(todo.deadline, font_size="11px", color="var(--text-dim)"),
                    spacing="1",
                    align="center",
                ),
                rx.box(),
            ),
            align="start",
            spacing="0",
            flex="1",
        ),
        rx.spacer(),
        _priority_chip(todo.priority),

        # Edit + Delete — visible only when NOT completed
        rx.cond(
            ~todo.is_completed,
            rx.hstack(
                rx.tooltip(
                    rx.box(
                        rx.icon("pencil", size=13),
                        on_click=AppState.start_edit_todo(todo.id),  # type: ignore[arg-type]
                        cursor="pointer",
                        color="var(--text-muted)",
                        _hover={"color": "#818cf8"},
                        transition="color 0.15s ease",
                    ),
                    content="Modifica",
                    side="top",
                ),
                rx.tooltip(
                    rx.box(
                        rx.icon("trash-2", size=13),
                        on_click=AppState.delete_todo(todo.id),  # type: ignore[arg-type]
                        cursor="pointer",
                        color="var(--text-muted)",
                        _hover={"color": "#ef4444"},
                        transition="color 0.15s ease",
                    ),
                    content="Elimina",
                    side="top",
                ),
                spacing="2",
                align="center",
                margin_left="6px",
            ),
            # Completed: only show delete
            rx.tooltip(
                rx.box(
                    rx.icon("trash-2", size=13),
                    on_click=AppState.delete_todo(todo.id),  # type: ignore[arg-type]
                    cursor="pointer",
                    color="var(--text-dim)",
                    _hover={"color": "#ef4444"},
                    transition="color 0.15s ease",
                ),
                content="Elimina",
                side="top",
            ),
        ),

        width="100%",
        align="center",
        spacing="3",
    )

    return rx.box(
        rx.cond(is_editing, edit_form, normal_row),
        padding="10px 14px",
        border_radius="12px",
        background=rx.cond(todo.is_completed, "var(--panel-bg)", "var(--panel-bg)"),
        border=rx.cond(
            todo.is_completed,
            "1px solid var(--panel-border)",
            "1px solid var(--panel-border)",
        ),
        opacity=rx.cond(todo.is_completed, "0.55", "1"),
        transition="all 0.2s ease",
        _hover={"background": "var(--card-bg)"},
        width="100%",
    )
