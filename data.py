"""Cached data loaders and workspace analytics for NEXORA."""

from __future__ import annotations

from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Sequence

import pandas as pd
import streamlit as st


DOCUMENT_COLUMNS = [
    "filename",
    "relative_path",
    "category",
    "size_kb",
    "modified_at",
    "status",
]

ACTIVITY_COLUMNS = [
    "Date",
    "Questions",
]


@st.cache_data(ttl=30, show_spinner=False)
def load_document_inventory(data_root: str) -> pd.DataFrame:
    """Load cached metadata for all PDF documents in the workspace."""

    root = Path(data_root).expanduser().resolve()

    if not root.exists() or not root.is_dir():
        return pd.DataFrame(columns=DOCUMENT_COLUMNS)

    records: list[dict[str, Any]] = []

    for pdf_path in sorted(
        root.rglob("*.pdf"),
        key=lambda path: path.name.casefold(),
    ):
        if not pdf_path.is_file():
            continue

        try:
            stats = pdf_path.stat()

            relative_path = pdf_path.relative_to(root).as_posix()

            category = (
                "Demo corpus"
                if "sample_pdfs" in pdf_path.parts
                else "Workspace"
            )

            records.append({
                "filename": pdf_path.name,
                "relative_path": relative_path,
                "category": category,
                "size_kb": round(stats.st_size / 1024, 2),
                "modified_at": datetime.fromtimestamp(
                    stats.st_mtime
                ).strftime("%d %b %Y, %I:%M %p"),
                "status": "Available",
            })

        except OSError:
            continue

    if not records:
        return pd.DataFrame(columns=DOCUMENT_COLUMNS)

    return pd.DataFrame(
        records,
        columns=DOCUMENT_COLUMNS,
    )


@st.cache_data(ttl=30, show_spinner=False)
def load_query_activity(
    chat_history: list[dict],
    days: int = 7,
    reference_date: date | None = None,
) -> pd.DataFrame:
    """Build a cached daily query-activity dataframe."""

    if isinstance(days, bool) or not isinstance(days, int) or days <= 0:
        raise ValueError("days must be a positive integer.")

    today = reference_date or date.today()
    start_date = today - timedelta(days=days - 1)

    daily_counts: dict[date, int] = {}

    for message in chat_history:
        if not isinstance(message, dict):
            continue

        if message.get("role") != "user":
            continue

        timestamp_value = message.get("timestamp")

        if not isinstance(timestamp_value, str):
            continue

        try:
            timestamp = datetime.fromisoformat(
                timestamp_value
            ).date()

        except ValueError:
            continue

        if start_date <= timestamp <= today:
            daily_counts[timestamp] = (
                daily_counts.get(timestamp, 0) + 1
            )

    date_range = pd.date_range(
        start=start_date,
        end=today,
        freq="D",
    )

    records = [
        {
            "Date": timestamp,
            "Questions": daily_counts.get(
                timestamp.date(),
                0,
            ),
        }
        for timestamp in date_range
    ]

    return pd.DataFrame(
        records,
        columns=ACTIVITY_COLUMNS,
    )


@st.cache_data(ttl=30, show_spinner=False)
def load_workspace_metrics(
    data_root: str,
    chat_history: list[dict],
) -> dict[str, int]:
    """Calculate cached workspace-level dashboard metrics."""

    documents = load_document_inventory(data_root)

    question_count = sum(
        1
        for message in chat_history
        if isinstance(message, dict)
        and message.get("role") == "user"
    )

    return {
        "document_count": len(documents),
        "question_count": question_count,
    }


def invalidate_document_cache() -> None:
    """Invalidate the cached PDF inventory after document changes."""

    load_document_inventory.clear()
    load_workspace_metrics.clear()


def invalidate_activity_cache() -> None:
    """Invalidate cached query activity after new chat messages."""

    load_query_activity.clear()
    load_workspace_metrics.clear()


def invalidate_all_data_caches() -> None:
    """Invalidate all cached NEXORA workspace data."""

    load_document_inventory.clear()
    load_query_activity.clear()
    load_workspace_metrics.clear()
