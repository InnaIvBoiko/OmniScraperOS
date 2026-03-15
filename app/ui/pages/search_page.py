"""
app/ui/pages/search_page.py
----------------------------
Research page — web (Google CSE) and video (YouTube) search via the SearchAgent.
"""

import reflex as rx

from app.ui.state import AppState, SearchResultItem

_INPUT: dict = {
    "background": "var(--input-bg)",
    "border": "1px solid var(--input-border)",
    "border_radius": "12px",
    "color": "var(--input-color)",
    "font_size": "14px",
    "_placeholder": {"color": "var(--text-dim)"},
    "_focus": {"border_color": "rgba(251,191,36,0.55)", "outline": "none", "box_shadow": "0 0 0 3px rgba(251,191,36,0.10)"},
}

_RESULT_CARD: dict = {
    "background": "var(--card-bg)",
    "border": "1px solid var(--card-border)",
    "border_radius": "14px",
    "padding": "16px 18px",
    "width": "100%",
    "transition": "all 0.20s ease",
    "_hover": {
        "border_color": "rgba(251,191,36,0.30)",
        "transform": "translateY(-1px)",
    },
}


def _source_badge(source: str) -> rx.Component:
    return rx.badge(
        source.replace("_", " ").upper(),
        background=rx.cond(source == "youtube", "rgba(239,68,68,0.16)", "rgba(59,130,246,0.16)"),
        color=rx.cond(source == "youtube", "#fca5a5", "#93c5fd"),
        border=rx.cond(source == "youtube", "1px solid rgba(239,68,68,0.25)", "1px solid rgba(59,130,246,0.25)"),
        border_radius="6px",
        font_size="9px",
        font_weight="800",
        letter_spacing="0.07em",
        padding_x="8px",
        padding_y="3px",
    )


def _result_card(result: SearchResultItem) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.hstack(_source_badge(result.source), rx.spacer()),
            rx.link(
                result.title,
                href=result.url,
                is_external=True,
                font_size="15px",
                font_weight="700",
                color="#93c5fd",
                _hover={"color": "var(--text-primary)", "text_decoration": "underline"},
                line_height="1.35",
            ),
            rx.text(result.snippet, font_size="12px", color="var(--text-muted)", line_clamp=2),
            rx.text(result.url, font_size="11px", color="var(--text-dim)", line_clamp=1),
            align="start",
            spacing="2",
        ),
        style=_RESULT_CARD,
    )


def search_page() -> rx.Component:
    return rx.vstack(
        rx.vstack(
            rx.text("Research", font_size="26px", font_weight="800", color="var(--text-primary)", line_height="1"),
            rx.text("Web search via Google CSE · Video search via YouTube Data API", font_size="14px", color="var(--text-muted)"),
            align="start",
            spacing="1",
            margin_bottom="22px",
        ),
        rx.box(
            rx.vstack(
                rx.hstack(
                    rx.input(
                        placeholder="Search the web or YouTube...",
                        value=AppState.search_query,
                        on_change=AppState.set_search_query,
                        style=_INPUT,
                        flex="1",
                        height="42px",
                    ),
                    rx.hstack(
                        rx.button(
                            rx.hstack(rx.icon("globe", size=13), rx.text("Web")),
                            on_click=AppState.set_search_type("web"),
                            background=rx.cond(AppState.search_type == "web", "rgba(59,130,246,0.35)", "var(--input-bg)"),
                            color=rx.cond(AppState.search_type == "web", "#93c5fd", "var(--text-muted)"),
                            border=rx.cond(AppState.search_type == "web", "1px solid rgba(59,130,246,0.40)", "1px solid var(--input-border)"),
                            border_radius="10px",
                            font_size="13px",
                            font_weight="600",
                            height="42px",
                            padding_x="16px",
                            _hover={"opacity": "0.85"},
                        ),
                        rx.button(
                            rx.hstack(rx.icon("youtube", size=13), rx.text("Video")),
                            on_click=AppState.set_search_type("video"),
                            background=rx.cond(AppState.search_type == "video", "rgba(239,68,68,0.25)", "var(--input-bg)"),
                            color=rx.cond(AppState.search_type == "video", "#fca5a5", "var(--text-muted)"),
                            border=rx.cond(AppState.search_type == "video", "1px solid rgba(239,68,68,0.35)", "1px solid var(--input-border)"),
                            border_radius="10px",
                            font_size="13px",
                            font_weight="600",
                            height="42px",
                            padding_x="16px",
                            _hover={"opacity": "0.85"},
                        ),
                        spacing="2",
                    ),
                    rx.button(
                        rx.cond(AppState.is_searching, rx.spinner(size="2"), rx.hstack(rx.icon("search", size=15), rx.text("Search"))),
                        on_click=AppState.run_search,
                        background="linear-gradient(135deg, #f59e0b, #ef4444)",
                        color="white",
                        border_radius="12px",
                        font_weight="600",
                        font_size="14px",
                        height="42px",
                        padding_x="22px",
                        _hover={"opacity": "0.86"},
                        disabled=AppState.is_searching,
                    ),
                    spacing="3",
                    width="100%",
                ),
                spacing="0",
                width="100%",
            ),
            background="var(--panel-bg)",
            border="1px solid var(--panel-border)",
            border_radius="20px",
            padding="18px 20px",
            width="100%",
        ),
        rx.vstack(rx.foreach(AppState.search_results, _result_card), width="100%", spacing="3"),
        width="100%",
        spacing="5",
        padding="32px 36px",
    )
