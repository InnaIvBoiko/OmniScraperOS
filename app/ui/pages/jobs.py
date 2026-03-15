"""
app/ui/pages/jobs.py
---------------------
Jobs page — search + save job listings via the JobAgent (SerpApi).
"""

import reflex as rx

from app.ui.components.job_card import job_card
from app.ui.state import AppState

_INPUT: dict = {
    "background": "var(--input-bg)",
    "border": "1px solid var(--input-border)",
    "border_radius": "12px",
    "color": "var(--input-color)",
    "font_size": "14px",
    "_placeholder": {"color": "var(--text-dim)"},
    "_focus": {"border_color": "rgba(99,102,241,0.65)", "outline": "none", "box_shadow": "0 0 0 3px rgba(99,102,241,0.15)"},
}

_BTN_PRIMARY: dict = {
    "background": "linear-gradient(135deg, #6366f1, #a855f7)",
    "color": "white",
    "border_radius": "12px",
    "font_weight": "600",
    "font_size": "14px",
    "cursor": "pointer",
    "border": "none",
    "padding": "0 22px",
    "height": "42px",
    "_hover": {"opacity": "0.88", "transform": "translateY(-1px)"},
    "transition": "all 0.18s ease",
}

_RESULT_CARD: dict = {
    "background": "var(--card-bg)",
    "border": "1px solid var(--card-border)",
    "border_radius": "14px",
    "padding": "16px 18px",
    "width": "100%",
    "transition": "all 0.2s ease",
    "_hover": {
        "border_color": "rgba(99,102,241,0.40)",
        "transform": "translateY(-1px)",
    },
}


def _job_result_card(j: "JobSearchResult") -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.vstack(
                    rx.text(j.title, font_size="15px", font_weight="700", color="var(--text-primary)"),
                    rx.hstack(
                        rx.icon("building-2", size=13, color="var(--text-dim)"),
                        rx.text(j.company, font_size="13px", color="var(--text-secondary)"),
                        rx.text("·", color="var(--text-dim)"),
                        rx.icon("map-pin", size=13, color="var(--text-dim)"),
                        rx.text(j.location, font_size="13px", color="var(--text-muted)"),
                        spacing="1",
                        align="center",
                    ),
                    align="start",
                    spacing="1",
                    flex="1",
                ),
                rx.hstack(
                    rx.link(
                        rx.button(
                            rx.hstack(rx.icon("external-link", size=13), rx.text("Open")),
                            background="var(--input-bg)",
                            color="var(--text-secondary)",
                            border="1px solid var(--input-border)",
                            border_radius="8px",
                            font_size="12px",
                            font_weight="600",
                            padding="6px 14px",
                            _hover={"opacity": "0.8"},
                        ),
                        href=j.source_url,
                        is_external=True,
                    ),
                    rx.button(
                        rx.hstack(rx.icon("bookmark-plus", size=13), rx.text("Save")),
                        on_click=AppState.save_job_by_index(j.result_index),
                        background="rgba(99,102,241,0.20)",
                        color="#a5b4fc",
                        border="1px solid rgba(99,102,241,0.30)",
                        border_radius="8px",
                        font_size="12px",
                        font_weight="600",
                        padding="6px 14px",
                        _hover={"background": "rgba(99,102,241,0.35)"},
                    ),
                    spacing="2",
                ),
                align="center",
                width="100%",
            ),
            rx.hstack(
                rx.cond(
                    j.salary_range != "",
                    rx.hstack(
                        rx.icon("banknote", size=12, color="rgba(134,239,172,0.7)"),
                        rx.text(j.salary_range, font_size="12px", color="rgba(134,239,172,0.85)"),
                        spacing="1",
                        align="center",
                    ),
                    rx.box(),
                ),
                rx.spacer(),
                rx.text(j.post_date, font_size="11px", color="var(--text-dim)"),
                width="100%",
                align="center",
            ),
            width="100%",
            spacing="2",
            align="start",
        ),
        style=_RESULT_CARD,
    )


def jobs_page() -> rx.Component:
    return rx.vstack(
        rx.vstack(
            rx.text("Job Search", font_size="26px", font_weight="800", color="var(--text-primary)", line_height="1"),
            rx.text("Search millions of jobs powered by AI · Save the best ones", font_size="14px", color="var(--text-muted)"),
            align="start",
            spacing="1",
            margin_bottom="22px",
        ),
        rx.box(
            rx.hstack(
                rx.input(
                    placeholder="Job title, keywords, company...",
                    value=AppState.job_search_query,
                    on_change=AppState.set_job_search_query,
                    style=_INPUT,
                    flex="1",
                    height="42px",
                ),
                rx.input(
                    placeholder="Location (e.g. Remote, NYC)",
                    value=AppState.job_location,
                    on_change=AppState.set_job_location,
                    style=_INPUT,
                    width="220px",
                    height="42px",
                ),
                rx.button(
                    rx.cond(
                        AppState.is_searching_jobs,
                        rx.spinner(size="2"),
                        rx.hstack(rx.icon("search", size=15), rx.text("Search")),
                    ),
                    on_click=AppState.search_jobs,
                    style=_BTN_PRIMARY,
                    disabled=AppState.is_searching_jobs,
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
        rx.cond(
            AppState.job_search_results.length() > 0,
            rx.vstack(
                rx.hstack(
                    rx.icon("sparkles", size=14, color="rgba(99,102,241,0.8)"),
                    rx.text("Search Results", font_size="13px", font_weight="700", color="var(--text-muted)", letter_spacing="0.04em", text_transform="uppercase"),
                    align="center",
                    spacing="2",
                ),
                rx.foreach(AppState.job_search_results, _job_result_card),
                width="100%",
                spacing="3",
                align="start",
            ),
            rx.box(),
        ),
        rx.vstack(
            rx.hstack(
                rx.icon("bookmark-check", size=14, color="rgba(52,211,153,0.7)"),
                rx.text("Saved Jobs", font_size="13px", font_weight="700", color="var(--text-muted)", letter_spacing="0.04em", text_transform="uppercase"),
                align="center",
                spacing="2",
            ),
            rx.foreach(AppState.jobs, job_card),
            width="100%",
            spacing="3",
            align="start",
        ),
        width="100%",
        spacing="5",
        padding="32px 36px",
        on_mount=AppState.load_jobs,
    )
