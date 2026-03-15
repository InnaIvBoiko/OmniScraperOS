"""
app/ui/pages/notes.py
----------------------
Notes page — create, browse, edit and delete notes.
"""

import reflex as rx

from app.ui.state import AppState, Note

_INPUT: dict = {
    "background": "var(--input-bg)",
    "border": "1px solid var(--input-border)",
    "border_radius": "10px",
    "color": "var(--input-color)",
    "font_size": "14px",
    "_placeholder": {"color": "var(--text-dim)"},
    "_focus": {"border_color": "rgba(168,85,247,0.60)", "outline": "none", "box_shadow": "0 0 0 3px rgba(168,85,247,0.12)"},
}

_NOTE_CARD: dict = {
    "background": "var(--card-bg)",
    "backdrop_filter": "blur(14px)",
    "border": "1px solid var(--card-border)",
    "border_radius": "16px",
    "padding": "18px",
    "transition": "all 0.22s ease",
}


def _tag_chip(tag: str) -> rx.Component:
    return rx.badge(
        tag.strip(),
        background="rgba(168,85,247,0.14)",
        color="#d8b4fe",
        border="1px solid rgba(168,85,247,0.22)",
        border_radius="6px",
        font_size="10px",
        font_weight="600",
        padding_x="8px",
        padding_y="3px",
    )


def _note_card(note: Note) -> rx.Component:
    is_editing = AppState.editing_note_id == note.id

    # ---- Edit form ----
    edit_form = rx.vstack(
        rx.input(
            value=AppState.editing_note_title,
            on_change=AppState.set_editing_note_title,
            style={**_INPUT, "font_weight": "700"},
            width="100%",
        ),
        rx.text_area(
            value=AppState.editing_note_content,
            on_change=AppState.set_editing_note_content,
            style={**_INPUT, "resize": "vertical", "min_height": "80px"},
            width="100%",
            rows="3",
        ),
        rx.input(
            value=AppState.editing_note_tags,
            on_change=AppState.set_editing_note_tags,
            placeholder="Tags (comma-separated)",
            style=_INPUT,
            width="100%",
        ),
        rx.hstack(
            rx.button(
                rx.hstack(rx.icon("check", size=13), rx.text("Save")),
                on_click=AppState.save_edit_note,
                background="linear-gradient(135deg, #a855f7, #6366f1)",
                color="white",
                border_radius="8px",
                font_size="12px",
                font_weight="600",
                padding="5px 14px",
                _hover={"opacity": "0.86"},
            ),
            rx.button(
                rx.text("Cancel"),
                on_click=AppState.cancel_edit_note,
                background="var(--input-bg)",
                color="var(--text-muted)",
                border="1px solid var(--input-border)",
                border_radius="8px",
                font_size="12px",
                font_weight="600",
                padding="5px 14px",
                _hover={"opacity": "0.75"},
            ),
            spacing="2",
        ),
        align="start",
        spacing="2",
        width="100%",
    )

    # ---- Read view ----
    read_view = rx.vstack(
        rx.hstack(
            rx.text(note.title, font_size="15px", font_weight="700", color="var(--text-primary)", flex="1"),
            rx.hstack(
                rx.tooltip(
                    rx.box(
                        rx.icon("pencil", size=13),
                        on_click=AppState.start_edit_note(note.id),  # type: ignore[arg-type]
                        cursor="pointer",
                        color="var(--text-muted)",
                        _hover={"color": "#a855f7"},
                        transition="color 0.15s ease",
                    ),
                    content="Modifica",
                    side="top",
                ),
                rx.tooltip(
                    rx.box(
                        rx.icon("trash-2", size=13),
                        on_click=AppState.delete_note(note.id),  # type: ignore[arg-type]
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
            ),
            width="100%",
            align="center",
        ),
        rx.text(note.content, font_size="12px", color="var(--text-muted)", line_clamp=3),
        rx.cond(
            note.tags != "",
            rx.hstack(rx.foreach(note.tags.split(","), _tag_chip), flex_wrap="wrap", spacing="1", margin_top="4px"),
            rx.box(),
        ),
        align="start",
        spacing="2",
        width="100%",
    )

    return rx.box(
        rx.cond(is_editing, edit_form, read_view),
        style={
            **_NOTE_CARD,
            "_hover": {"border_color": "rgba(168,85,247,0.35)", "transform": "translateY(-2px)", "box_shadow": "0 8px 28px rgba(0,0,0,0.22)"},
        },
    )


def notes_page() -> rx.Component:
    return rx.vstack(
        rx.vstack(
            rx.text("Notes", font_size="26px", font_weight="800", color="var(--text-primary)", line_height="1"),
            rx.text("Capture research, ideas, and interview prep", font_size="14px", color="var(--text-muted)"),
            align="start",
            spacing="1",
            margin_bottom="22px",
        ),
        rx.box(
            rx.vstack(
                rx.hstack(
                    rx.icon("notebook-pen", size=15, color="rgba(168,85,247,0.7)"),
                    rx.text("New Note", font_size="13px", font_weight="700", color="var(--text-muted)", letter_spacing="0.04em", text_transform="uppercase"),
                    spacing="2",
                    align="center",
                    margin_bottom="8px",
                ),
                rx.input(placeholder="Title", value=AppState.new_note_title, on_change=AppState.set_new_note_title, style=_INPUT, width="100%"),
                rx.text_area(
                    placeholder="Write your note...",
                    value=AppState.new_note_content,
                    on_change=AppState.set_new_note_content,
                    style={**_INPUT, "resize": "vertical", "min_height": "90px"},
                    width="100%",
                    rows="4",
                ),
                rx.input(placeholder="Tags (comma-separated: interview, research, offer)", value=AppState.new_note_tags, on_change=AppState.set_new_note_tags, style=_INPUT, width="100%"),
                rx.button(
                    rx.hstack(rx.icon("plus", size=15), rx.text("Save Note")),
                    on_click=AppState.create_note,
                    background="linear-gradient(135deg, #a855f7, #6366f1)",
                    color="white",
                    border_radius="10px",
                    font_weight="600",
                    font_size="14px",
                    padding="8px 20px",
                    _hover={"opacity": "0.86", "transform": "translateY(-1px)"},
                    transition="all 0.18s ease",
                ),
                align="start",
                spacing="3",
                width="100%",
            ),
            background="var(--panel-bg)",
            border="1px solid var(--panel-border)",
            border_radius="20px",
            padding="20px",
            width="100%",
        ),
        rx.grid(rx.foreach(AppState.notes, _note_card), columns="3", spacing="4", width="100%"),
        width="100%",
        spacing="5",
        padding="32px 36px",
        on_mount=AppState.load_notes,
    )
