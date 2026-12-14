"""Reusable UI components for the NEXORA Streamlit application."""

from __future__ import annotations

import html
import math
from uuid import uuid4

from datetime import date
from typing import Literal, Sequence
from uuid import uuid4

import streamlit as st


BadgeVariant = Literal["success", "warning", "danger"]
ChatRole = Literal["user", "assistant"]


def _escape(value: object) -> str:
    """Safely escape text before inserting it into HTML."""

    return html.escape(str(value), quote=True)



def _sparkline_svg(values: Sequence[float] | None) -> str:
    """Generate a compact SVG sparkline from numeric values."""

    if not values or len(values) < 2:
        return ""

    valid_values: list[float] = []

    for value in values:
        try:
            number = float(value)
        except (TypeError, ValueError):
            continue

        if math.isfinite(number):
            valid_values.append(number)

    if len(valid_values) < 2:
        return ""

    minimum = min(valid_values)
    maximum = max(valid_values)
    value_range = maximum - minimum or 1.0

    coordinates = []

    for index, value in enumerate(valid_values):
        x = index * 100 / (len(valid_values) - 1)
        y = 24 - ((value - minimum) / value_range) * 20
        coordinates.append(f"{x:.2f},{y:.2f}")

    points = " ".join(coordinates)
    gradient_id = f"nxSparkGradient_{uuid4().hex}"

    return (
        f'<svg viewBox="0 0 100 28" width="100%" height="28" '
        f'preserveAspectRatio="none" aria-label="Metric trend">'
        f'<defs><linearGradient id="{gradient_id}" x1="0" y1="0" '
        f'x2="1" y2="0">'
        f'<stop offset="0%" stop-color="var(--nx-color-violet)"/>'
        f'<stop offset="100%" stop-color="var(--nx-color-cyan)"/>'
        f'</linearGradient></defs>'
        f'<polyline points="{points}" fill="none" '
        f'stroke="url(#{gradient_id})" stroke-width="2.5" '
        f'stroke-linecap="round" stroke-linejoin="round"/>'
        f'</svg>'
    )


def render_sidebar_brand() -> None:
    """Display the NEXORA brand identity in the sidebar."""

    st.markdown(
        """
        <div class="nx-icon-orb">✦</div>
        <h2>NEXORA</h2>
        <div class="nx-eyebrow">LOCAL DOCUMENT INTELLIGENCE</div>
        """,
        unsafe_allow_html=True,
    )


def render_profile_chip(
    user_name: str = "Workspace User",
    role: str = "Local workspace",
    avatar: str = "N"
) -> None:
    """Display the active workspace profile."""

    safe_name = _escape(user_name)
    safe_role = _escape(role)
    safe_avatar = _escape(avatar[:2].upper())

    st.markdown(
        f"""
        <div class="nx-glass-static">
            <div class="nx-avatar">{safe_avatar}</div>
            <p><strong>{safe_name}</strong></p>
            <div class="nx-card-subtitle">{safe_role}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_hero_header(
    user_name: str = "there",
    summary: str = (
        "Your workspace for intelligent, context-aware document discovery."
    ),
    current_date: date | None = None
) -> None:
    """Display the main application greeting and summary."""

    display_date = current_date or date.today()
    formatted_date = display_date.strftime("%A, %d %B %Y")

    safe_name = _escape(user_name)
    safe_summary = _escape(summary)
    safe_date = _escape(formatted_date)

    st.markdown(
        f"""
        <div class="nx-eyebrow">YOUR INTELLIGENCE WORKSPACE</div>
        <h1>
            Welcome back, {safe_name}.
            <span class="nx-gradient-text">Think beyond documents.</span>
        </h1>
        <p>{safe_summary}</p>
        <div class="nx-card-subtitle">📅 {safe_date}</div>
        """,
        unsafe_allow_html=True,
    )


def render_section_header(
    title: str,
    description: str | None = None,
    eyebrow: str | None = None
) -> None:
    """Render a consistent section heading."""

    parts = []

    if eyebrow:
        parts.append(
            f'<div class="nx-eyebrow">{_escape(eyebrow)}</div>'
        )

    parts.append(f"<h2>{_escape(title)}</h2>")

    if description:
        parts.append(f"<p>{_escape(description)}</p>")

    st.markdown(
        "\n".join(parts),
        unsafe_allow_html=True,
    )


def render_badge(
    label: str,
    variant: BadgeVariant = "success"
) -> None:
    """Display a semantic status badge."""

    if variant not in ("success", "warning", "danger"):
        raise ValueError("Invalid badge variant.")

    safe_label = _escape(label)

    st.markdown(
        f'<span class="nx-badge nx-badge--{variant}">'
        f'{safe_label}</span>',
        unsafe_allow_html=True,
    )

def render_metric_card(
    label: str,
    value: str | int | float,
    icon: str = "✦",
    delta: str | None = None,
    positive: bool = True,
    sparkline: Sequence[float] | None = None,
    stagger: int = 1
) -> None:
    """Display a consistently sized glass metric card."""

    safe_label = _escape(label)
    safe_value = _escape(value)
    safe_icon = _escape(icon)

    stagger_class = (
        f"nx-stagger-{stagger}"
        if stagger in range(1, 5)
        else ""
    )

    delta_html = ""

    if delta:
        variant = "success" if positive else "danger"
        delta_html = (
            f'<span class="nx-badge nx-badge--{variant}">'
            f'{_escape(delta)}</span>'
        )

    sparkline_html = _sparkline_svg(sparkline)

    # Keep the complete HTML in one compact string.
    # This prevents Streamlit Markdown from rendering
    # closing HTML tags as visible code blocks.
    card_html = (
        f'<div class="nx-glass nx-metric-card {stagger_class}">'
        f'<div class="nx-metric-main">'
        f'<div class="nx-icon-orb">{safe_icon}</div>'
        f'<div class="nx-card-subtitle">{safe_label}</div>'
        f'<div class="nx-metric-value">{safe_value}</div>'
        f'{delta_html}'
        f'</div>'
        f'<div class="nx-sparkline-slot">{sparkline_html}</div>'
        f'</div>'
    )

    st.markdown(
        card_html,
        unsafe_allow_html=True,
    )


def render_glass_card(
    title: str,
    body: str,
    icon: str = "✦",
    caption: str | None = None
) -> None:
    """Display a reusable glass card containing plain text."""

    safe_title = _escape(title)
    safe_body = _escape(body).replace("\n", "<br>")
    safe_icon = _escape(icon)

    caption_html = ""

    if caption:
        caption_html = (
            f'<div class="nx-card-subtitle">'
            f'{_escape(caption)}</div>'
        )

    st.markdown(
        f"""
        <div class="nx-glass">
            <div class="nx-icon-orb">{safe_icon}</div>
            <h3>{safe_title}</h3>
            <p>{safe_body}</p>
            {caption_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_empty_state(
    title: str,
    description: str,
    icon: str = "📂"
) -> None:
    """Display a friendly empty state for sections without content."""

    st.markdown(
        f"""
        <div class="nx-empty-state">
            <div class="nx-empty-icon">{_escape(icon)}</div>
            <div class="nx-empty-title">{_escape(title)}</div>
            <div class="nx-empty-description">
                {_escape(description)}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_document_row(
    filename: str,
    pages: int = 0,
    chunks: int = 0,
    status: str = "Indexed",
    variant: BadgeVariant = "success"
) -> None:
    """Display a document entry with its processing information."""

    if variant not in ("success", "warning", "danger"):
        raise ValueError("Invalid badge variant.")

    safe_filename = _escape(filename)
    safe_pages = _escape(pages)
    safe_chunks = _escape(chunks)
    safe_status = _escape(status)

    st.markdown(
        f"""
        <div class="nx-glass-static">
            <div class="nx-icon-orb">📄</div>
            <h3>{safe_filename}</h3>
            <div class="nx-card-subtitle">
                {safe_pages} pages · {safe_chunks} chunks
            </div>
            <span class="nx-badge nx-badge--{variant}">
                {safe_status}
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_source_citations(citations: list[dict]) -> None:
    """Display validated PDF citation references."""

    if not citations:
        render_empty_state(
            title="No citations available",
            description=(
                "No verified document references were returned for this answer."
            ),
            icon="🔎",
        )
        return

    st.markdown(
        '<div class="nx-eyebrow">VERIFIED DOCUMENT REFERENCES</div>',
        unsafe_allow_html=True,
    )

    for citation in citations:
        source_id = _escape(
            citation.get("source_id", "Unknown")
        )
        filename = _escape(
            citation.get("source", "Unknown document")
        )
        page = _escape(
            citation.get("page", "Unknown")
        )

        st.markdown(
            f"""
            <div class="nx-glass-static">
                <div class="nx-icon-orb">📄</div>
                <h3>{filename}</h3>
                <div class="nx-card-subtitle">
                    Reference [{source_id}] · Page {page}
                </div>
                <span class="nx-badge nx-badge--success">
                    Citation validated
                </span>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_chat_message(
    role: ChatRole,
    content: str
) -> None:
    """Render a conversation message using Streamlit chat components."""

    if role not in ("user", "assistant"):
        raise ValueError("Chat role must be 'user' or 'assistant'.")

    avatar = "👤" if role == "user" else "✦"

    with st.chat_message(role):
        st.markdown(content)


def render_status_card(
    label: str,
    status: str,
    variant: BadgeVariant = "success",
    icon: str = "●"
) -> None:
    """Display a compact system or service status card."""

    if variant not in ("success", "warning", "danger"):
        raise ValueError("Invalid badge variant.")

    st.markdown(
        f"""
        <div class="nx-glass-static">
            <div class="nx-icon-orb">{_escape(icon)}</div>
            <div class="nx-card-title">{_escape(label)}</div>
            <span class="nx-badge nx-badge--{variant}">
                {_escape(status)}
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )
