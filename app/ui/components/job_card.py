"""
app/ui/components/job_card.py
------------------------------
Glassmorphic job result card component (Material Design 3 surface style).

Used on both the Jobs page (saved jobs) and the Dashboard (recent jobs).
"""

import reflex as rx

from app.ui.state import AppState, Job

# ---------------------------------------------------------------------------
# Styles
# ---------------------------------------------------------------------------

CARD_STYLE: dict = {
    "background": "var(--card-bg)",
    "backdrop_filter": "blur(16px)",
    "border": "1px solid var(--card-border)",
    "border_radius": "18px",
    "padding": "18px 20px",
    "width": "100%",
    "transition": "all 0.22s cubic-bezier(0.4, 0, 0.2, 1)",
    "_hover": {
        "background": "var(--card-bg)",
        "border_color": "rgba(99, 102, 241, 0.45)",
        "transform": "translateY(-2px)",
        "box_shadow": "0 10px 36px rgba(0, 0, 0, 0.28)",
    },
}

_STATUS_STYLES: dict = {
    "saved": {
        "background": "rgba(59, 130, 246, 0.18)",
        "color": "#93c5fd",
        "border": "1px solid rgba(59, 130, 246, 0.28)",
    },
    "applied": {
        "background": "rgba(34, 197, 94, 0.18)",
        "color": "#86efac",
        "border": "1px solid rgba(34, 197, 94, 0.28)",
    },
}


# ---------------------------------------------------------------------------
# Component
# ---------------------------------------------------------------------------


def _status_badge(status: str) -> rx.Component:
    """Coloured pill badge for job status (saved / applied)."""
    return rx.badge(
        rx.cond(status == "applied", "Applied", "Saved"),
        padding_x="10px",
        padding_y="3px",
        border_radius="8px",
        font_size="10px",
        font_weight="700",
        letter_spacing="0.06em",
        text_transform="uppercase",
        background=rx.cond(status == "applied", "rgba(34,197,94,0.18)", "rgba(59,130,246,0.18)"),
        color=rx.cond(status == "applied", "#86efac", "#93c5fd"),
        border=rx.cond(
            status == "applied",
            "1px solid rgba(34,197,94,0.28)",
            "1px solid rgba(59,130,246,0.28)",
        ),
    )


def job_card(job: Job) -> rx.Component:
    """
    Renders a single glassmorphic job card.

    Displays: title, status badge, company, location, salary (if available), post date.
    """
    return rx.box(
        rx.vstack(
            # Top row: title + status badge (click badge to remove from saved)
            rx.hstack(
                rx.text(
                    job.title,
                    font_size="15px",
                    font_weight="700",
                    color="var(--text-primary)",
                    flex="1",
                ),
                rx.tooltip(
                    rx.box(
                        _status_badge(job.status),
                        on_click=AppState.delete_job(job.id),
                        cursor="pointer",
                        _hover={"opacity": "0.65"},
                        transition="opacity 0.15s ease",
                    ),
                    content="Click to remove from saved",
                    side="left",
                ),
                width="100%",
                align="center",
            ),

            # Company + location row
            rx.hstack(
                rx.icon("building-2", size=13, color="var(--text-dim)"),
                rx.text(job.company, font_size="13px", color="var(--text-secondary)"),
                rx.text("·", color="var(--text-dim)", font_size="13px"),
                rx.icon("map-pin", size=13, color="var(--text-dim)"),
                rx.text(job.location, font_size="13px", color="var(--text-secondary)"),
                spacing="1",
                align="center",
            ),

            # Salary + post date + open button row
            rx.hstack(
                rx.cond(
                    job.salary_range != "",
                    rx.hstack(
                        rx.icon("banknote", size=13, color="rgba(134,239,172,0.75)"),
                        rx.text(
                            job.salary_range,
                            font_size="12px",
                            color="rgba(134,239,172,0.85)",
                            font_weight="500",
                        ),
                        spacing="1",
                        align="center",
                    ),
                    rx.box(),
                ),
                rx.spacer(),
                rx.text(
                    job.post_date,
                    font_size="11px",
                    color="var(--text-dim)",
                    font_style="italic",
                ),
                rx.cond(
                    job.source_url != "",
                    rx.link(
                        rx.button(
                            rx.hstack(rx.icon("external-link", size=12), rx.text("Open")),
                            background="var(--input-bg)",
                            color="var(--text-secondary)",
                            border="1px solid var(--input-border)",
                            border_radius="7px",
                            font_size="11px",
                            font_weight="600",
                            padding="4px 10px",
                            _hover={"background": "var(--card-bg)"},
                        ),
                        href=job.source_url,
                        is_external=True,
                    ),
                    rx.box(),
                ),
                width="100%",
                align="center",
                spacing="2",
            ),

            align="start",
            spacing="2",
            width="100%",
        ),
        style=CARD_STYLE,
    )
