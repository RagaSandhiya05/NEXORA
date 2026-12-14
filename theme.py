"""NEXORA visual design system and global Streamlit styling."""

from __future__ import annotations

import streamlit as st


# Edit this dictionary to change the application's complete color palette.
COLORS: dict[str, str] = {
    "bg_start": "#0B0F1E",
    "bg_end": "#111827",
    "surface": "rgba(255, 255, 255, 0.06)",
    "surface_strong": "rgba(255, 255, 255, 0.09)",
    "surface_hover": "rgba(255, 255, 255, 0.10)",
    "border": "rgba(255, 255, 255, 0.12)",
    "border_hover": "rgba(124, 92, 255, 0.42)",
    "text_primary": "#F8FAFC",
    "text_secondary": "#94A3B8",
    "text_muted": "#64748B",
    "violet": "#7C5CFF",
    "cyan": "#22D3EE",
    "success": "#34D399",
    "success_bg": "rgba(52, 211, 153, 0.15)",
    "warning": "#FBBF24",
    "warning_bg": "rgba(251, 191, 36, 0.15)",
    "danger": "#F87171",
    "danger_bg": "rgba(248, 113, 113, 0.15)",
    "orb_violet": "rgba(124, 92, 255, 0.18)",
    "orb_cyan": "rgba(34, 211, 238, 0.13)",
    "glass_shadow": "rgba(0, 0, 0, 0.35)",
    "focus_ring": "rgba(124, 92, 255, 0.35)",
}


# Shared layout, typography, motion and component design tokens.
DESIGN_TOKENS: dict[str, str] = {
    "font_family": (
        "'Inter', system-ui, -apple-system, BlinkMacSystemFont, "
        "'Segoe UI', sans-serif"
    ),
    "page_max_width": "1200px",
    "page_padding_top": "2rem",
    "page_padding_inline": "2rem",
    "page_padding_bottom": "3rem",
    "sidebar_width": "280px",
    "card_radius": "20px",
    "card_padding": "24px",
    "card_gap": "20px",
    "control_radius": "12px",
    "button_radius": "12px",
    "glass_blur": "16px",
    "card_shadow": (
        "0 8px 32px var(--nx-color-glass-shadow), "
        "inset 0 1px 0 rgba(255, 255, 255, 0.08)"
    ),
    "transition": "200ms ease",
    "animation_duration": "300ms",
    "animation_stagger": "60ms",
    "heading_tracking": "-0.02em",
    "page_title_size": "36px",
    "section_title_size": "22px",
    "card_title_size": "16px",
    "body_size": "15px",
    "caption_size": "13px",
    "metric_size": "32px",
    "scrollbar_size": "8px",
    "orb_size": "420px",
    "content_line_height": "1.65",
}


def _build_css_variables() -> str:
    """Convert the palette and design tokens into CSS custom properties."""

    color_variables = "\n".join(
        f"  --nx-color-{name.replace('_', '-')}: {value};"
        for name, value in COLORS.items()
    )

    design_variables = "\n".join(
        f"  --nx-{name.replace('_', '-')}: {value};"
        for name, value in DESIGN_TOKENS.items()
    )

    return (
        ":root {\n"
        f"{color_variables}\n"
        f"{design_variables}\n"
        "  --nx-accent-gradient: linear-gradient("
        "135deg, var(--nx-color-violet), var(--nx-color-cyan));\n"
        "}\n"
    )


def build_global_css() -> str:
    """Build the complete global stylesheet from the design tokens."""

    variables = _build_css_variables()

    stylesheet = """
/* NEXORA — Global Glassmorphism Design System */

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

/* ---------- Application foundation ---------- */

:root {
    color-scheme: dark;
}

html,
body,
[data-testid="stAppViewContainer"],
[data-testid="stApp"] {
    font-family: var(--nx-font-family);
    color: var(--nx-color-text-primary);
}

[data-testid="stAppViewContainer"] {
    background:
        linear-gradient(
            135deg,
            var(--nx-color-bg-start),
            var(--nx-color-bg-end)
        );
    min-height: 100vh;
}

/* Soft ambient color orbs behind the application. */

[data-testid="stAppViewContainer"]::before {
    content: "";
    position: fixed;
    inset: 0;
    z-index: 0;
    pointer-events: none;
    background:
        radial-gradient(
            circle at 12% 18%,
            var(--nx-color-orb-violet),
            transparent 34%
        ),
        radial-gradient(
            circle at 88% 78%,
            var(--nx-color-orb-cyan),
            transparent 32%
        );
    filter: blur(40px);
}

[data-testid="stMain"] {
    position: relative;
    z-index: 1;
    background: transparent;
}

[data-testid="stMainBlockContainer"] {
    position: relative;
    z-index: 1;
    max-width: var(--nx-page-max-width);
    padding-top: var(--nx-page-padding-top);
    padding-left: var(--nx-page-padding-inline);
    padding-right: var(--nx-page-padding-inline);
    padding-bottom: var(--nx-page-padding-bottom);
}

[data-testid="stHeader"] {
    background: transparent;
}

/* ---------- Sidebar ---------- */

[data-testid="stSidebar"] {
    background: rgba(12, 17, 34, 0.76);
    border-right: 1px solid var(--nx-color-border);
    backdrop-filter: blur(var(--nx-glass-blur)) saturate(180%);
    -webkit-backdrop-filter: blur(var(--nx-glass-blur)) saturate(180%);
}

[data-testid="stSidebar"] > div:first-child {
    background: transparent;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: var(--nx-color-text-secondary);
}

/* ---------- Typography ---------- */

h1, h2, h3, h4, h5, h6 {
    color: var(--nx-color-text-primary);
    font-family: var(--nx-font-family);
    letter-spacing: var(--nx-heading-tracking);
}

h1 {
    font-size: var(--nx-page-title-size);
    font-weight: 600;
    line-height: 1.2;
}

h2 {
    font-size: var(--nx-section-title-size);
    font-weight: 600;
}

h3 {
    font-size: var(--nx-card-title-size);
    font-weight: 600;
}

p, li {
    color: var(--nx-color-text-secondary);
    font-size: var(--nx-body-size);
    line-height: var(--nx-content-line-height);
}

small,
.nx-caption {
    color: var(--nx-color-text-secondary);
    font-size: var(--nx-caption-size);
}

.nx-muted {
    color: var(--nx-color-text-secondary);
}

.nx-eyebrow {
    color: var(--nx-color-cyan);
    font-size: var(--nx-caption-size);
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
}

.nx-gradient-text {
    background: var(--nx-accent-gradient);
    background-clip: text;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

/* ---------- Glass surfaces ---------- */

.nx-glass {
    background: var(--nx-color-surface);
    backdrop-filter: blur(var(--nx-glass-blur)) saturate(180%);
    -webkit-backdrop-filter: blur(var(--nx-glass-blur)) saturate(180%);
    border: 1px solid var(--nx-color-border);
    border-radius: var(--nx-card-radius);
    padding: var(--nx-card-padding);
    box-shadow: var(--nx-card-shadow);
    transition:
        transform var(--nx-transition),
        border-color var(--nx-transition),
        background var(--nx-transition),
        box-shadow var(--nx-transition);
    animation: nxFadeInUp var(--nx-animation-duration) ease both;
}

.nx-glass:hover {
    transform: translateY(-2px);
    border-color: var(--nx-color-border-hover);
    background: var(--nx-color-surface-hover);
    box-shadow:
        0 12px 36px var(--nx-color-glass-shadow),
        0 0 24px rgba(124, 92, 255, 0.08),
        inset 0 1px 0 rgba(255, 255, 255, 0.10);
}

.nx-glass-static {
    background: var(--nx-color-surface);
    backdrop-filter: blur(var(--nx-glass-blur)) saturate(180%);
    -webkit-backdrop-filter: blur(var(--nx-glass-blur)) saturate(180%);
    border: 1px solid var(--nx-color-border);
    border-radius: var(--nx-card-radius);
    padding: var(--nx-card-padding);
    box-shadow: var(--nx-card-shadow);
}

/* ---------- Native Streamlit glass containers ---------- */

/* Use real bordered Streamlit containers instead of opening and
   closing HTML elements across separate st.markdown calls. */

[data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--nx-color-surface) !important;
    border: 1px solid var(--nx-color-border) !important;
    border-radius: var(--nx-card-radius) !important;
    backdrop-filter: blur(var(--nx-glass-blur)) saturate(180%);
    -webkit-backdrop-filter: blur(var(--nx-glass-blur)) saturate(180%);
    box-shadow: var(--nx-card-shadow);
    transition:
        border-color var(--nx-transition),
        background var(--nx-transition),
        box-shadow var(--nx-transition);
}

[data-testid="stVerticalBlockBorderWrapper"]:hover {
    border-color: var(--nx-color-border-hover) !important;
}

/* ---------- Custom metric cards ---------- */

.nx-metric-card {
    min-height: 232px;
    height: 232px;
    box-sizing: border-box;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}

.nx-metric-value {
    color: var(--nx-color-text-primary);
    font-size: var(--nx-metric-size);
    font-weight: 600;
    line-height: 1.2;
    font-variant-numeric: tabular-nums;
    margin: 12px 0;
}

.nx-sparkline-slot {
    height: 28px;
    min-height: 28px;
    width: 100%;
}

.nx-metric-card .nx-badge {
    align-self: flex-start;
}

/* ---------- Card typography ---------- */

.nx-card-title {
    color: var(--nx-color-text-primary);
    font-size: var(--nx-card-title-size);
    font-weight: 600;
}

.nx-card-subtitle {
    color: var(--nx-color-text-secondary);
    font-size: var(--nx-caption-size);
}

/* ---------- Staggered entrance animations ---------- */

.nx-stagger-1 {
    animation-delay: calc(var(--nx-animation-stagger) * 1);
}

.nx-stagger-2 {
    animation-delay: calc(var(--nx-animation-stagger) * 2);
}

.nx-stagger-3 {
    animation-delay: calc(var(--nx-animation-stagger) * 3);
}

.nx-stagger-4 {
    animation-delay: calc(var(--nx-animation-stagger) * 4);
}

/* ---------- Icon orbs and badges ---------- */

.nx-icon-orb {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 44px;
    height: 44px;
    border-radius: 14px;
    color: white;
    background: linear-gradient(
        135deg,
        rgba(124, 92, 255, 0.24),
        rgba(34, 211, 238, 0.16)
    );
    border: 1px solid rgba(255, 255, 255, 0.12);
    font-size: 20px;
}

.nx-badge {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    padding: 5px 10px;
    border-radius: 999px;
    font-size: var(--nx-caption-size);
    font-weight: 600;
    white-space: nowrap;
}

.nx-badge--success {
    color: var(--nx-color-success);
    background: var(--nx-color-success-bg);
}

.nx-badge--warning {
    color: var(--nx-color-warning);
    background: var(--nx-color-warning-bg);
}

.nx-badge--danger {
    color: var(--nx-color-danger);
    background: var(--nx-color-danger-bg);
}

.nx-avatar {
    width: 38px;
    height: 38px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    border-radius: 50%;
    background: var(--nx-accent-gradient);
    color: white;
    font-weight: 700;
    font-size: var(--nx-caption-size);
}

/* ---------- Native Streamlit metrics ---------- */

[data-testid="stMetric"] {
    background: var(--nx-color-surface);
    backdrop-filter: blur(var(--nx-glass-blur));
    -webkit-backdrop-filter: blur(var(--nx-glass-blur));
    border: 1px solid var(--nx-color-border);
    border-radius: var(--nx-card-radius);
    padding: var(--nx-card-padding);
    box-shadow: var(--nx-card-shadow);
}

[data-testid="stMetricLabel"] {
    color: var(--nx-color-text-secondary);
}

[data-testid="stMetricValue"] {
    color: var(--nx-color-text-primary);
    font-size: var(--nx-metric-size);
    font-variant-numeric: tabular-nums;
    font-weight: 600;
}

[data-testid="stMetricDelta"] {
    font-size: var(--nx-caption-size);
}

/* ---------- Buttons ---------- */

[data-testid="stButton"] button,
[data-testid="stDownloadButton"] button,
[data-testid="stFormSubmitButton"] button {
    border-radius: var(--nx-button-radius);
    border: 1px solid var(--nx-color-border);
    background: var(--nx-color-surface);
    color: var(--nx-color-text-primary);
    font-family: var(--nx-font-family);
    font-weight: 600;
    transition:
        transform var(--nx-transition),
        border-color var(--nx-transition),
        background var(--nx-transition),
        box-shadow var(--nx-transition);
}

[data-testid="stButton"] button:hover,
[data-testid="stDownloadButton"] button:hover,
[data-testid="stFormSubmitButton"] button:hover {
    transform: translateY(-1px);
    border-color: var(--nx-color-border-hover);
    color: var(--nx-color-text-primary);
    box-shadow: 0 0 20px rgba(124, 92, 255, 0.12);
}

[data-testid="stButton"] button[kind="primary"],
[data-testid="stFormSubmitButton"] button[kind="primary"] {
    background: var(--nx-accent-gradient);
    border: none;
    color: #FFFFFF !important;
    box-shadow: 0 5px 20px rgba(124, 92, 255, 0.22);
}

[data-testid="stButton"] button[kind="primary"]:hover,
[data-testid="stFormSubmitButton"] button[kind="primary"]:hover {
    color: #FFFFFF;
    box-shadow: 0 8px 26px rgba(124, 92, 255, 0.34);
}

/* ---------- Input controls ---------- */

[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stNumberInput"] input {
    background: var(--nx-color-surface);
    color: var(--nx-color-text-primary);
    border: 1px solid var(--nx-color-border);
    border-radius: var(--nx-control-radius);
    font-family: var(--nx-font-family);
    transition:
        border-color var(--nx-transition),
        box-shadow var(--nx-transition);
}

[data-testid="stTextInput"] input::placeholder,
[data-testid="stTextArea"] textarea::placeholder {
    color: var(--nx-color-text-muted);
}

[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stMultiSelect"] [data-baseweb="select"] > div {
    background: var(--nx-color-surface);
    border-color: var(--nx-color-border);
    border-radius: var(--nx-control-radius);
    color: var(--nx-color-text-primary);
}

[data-testid="stSlider"] [data-baseweb="slider"] div[role="slider"] {
    border-color: var(--nx-color-violet);
    box-shadow: 0 0 0 3px var(--nx-color-focus-ring);
}

/* ---------- Tabs ---------- */

[data-testid="stTabs"] [data-baseweb="tab-list"] {
    gap: 8px;
    border-bottom: 1px solid var(--nx-color-border);
}

[data-testid="stTabs"] button[role="tab"] {
    color: var(--nx-color-text-secondary);
    border-radius:
        var(--nx-control-radius) var(--nx-control-radius) 0 0;
    transition:
        color var(--nx-transition),
        background var(--nx-transition);
}

[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
    color: var(--nx-color-text-primary);
    border-bottom-color: var(--nx-color-violet);
}

/* ---------- Native choice controls ---------- */

input[type="radio"],
input[type="checkbox"] {
    accent-color: var(--nx-color-violet);
}

/* ---------- Focus visibility ---------- */

:focus-visible {
    outline: 2px solid var(--nx-color-cyan) !important;
    outline-offset: 3px;
}

[data-testid="stTextInput"] input:focus,
[data-testid="stTextArea"] textarea:focus {
    border-color: var(--nx-color-violet);
    box-shadow: 0 0 0 3px var(--nx-color-focus-ring);
}

/* ---------- Empty state ---------- */

.nx-empty-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    gap: 12px;
    padding: 40px 24px;
    border: 1px dashed var(--nx-color-border-hover);
    border-radius: var(--nx-card-radius);
    background: rgba(255, 255, 255, 0.025);
}

.nx-empty-icon {
    font-size: 36px;
    line-height: 1;
}

.nx-empty-title {
    color: var(--nx-color-text-primary);
    font-size: var(--nx-card-title-size);
    font-weight: 600;
}

.nx-empty-description {
    color: var(--nx-color-text-secondary);
    font-size: var(--nx-body-size);
    max-width: 420px;
}

/* ---------- Dividers and content ---------- */

hr {
    border-color: var(--nx-color-border);
}

[data-testid="stAlert"] {
    border-radius: var(--nx-control-radius);
}

[data-testid="stDataFrame"] {
    border: 1px solid var(--nx-color-border);
    border-radius: var(--nx-control-radius);
    overflow: hidden;
}

[data-testid="stSpinner"] {
    color: var(--nx-color-cyan);
}

/* ---------- Scrollbars ---------- */

::-webkit-scrollbar {
    width: var(--nx-scrollbar-size);
    height: var(--nx-scrollbar-size);
}

::-webkit-scrollbar-track {
    background: transparent;
}

::-webkit-scrollbar-thumb {
    background: rgba(148, 163, 184, 0.28);
    border-radius: 999px;
}

::-webkit-scrollbar-thumb:hover {
    background: rgba(124, 92, 255, 0.55);
}

/* ---------- Animations ---------- */

@keyframes nxFadeInUp {
    from {
        opacity: 0;
        transform: translateY(12px);
    }

    to {
        opacity: 1;
        transform: translateY(0);
    }
}

/* ---------- Responsive layout ---------- */

@media (max-width: 768px) {
    [data-testid="stMainBlockContainer"] {
        padding-left: 1rem;
        padding-right: 1rem;
    }

    h1 {
        font-size: 29px;
    }

    .nx-glass,
    .nx-glass-static {
        padding: 18px;
    }
}

/* ---------- Accessibility ---------- */

@media (prefers-reduced-motion: reduce) {
    *,
    *::before,
    *::after {
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
        scroll-behavior: auto !important;
    }

    .nx-glass:hover {
        transform: none;
    }
}

/* ---------- Streamlit chrome ---------- */

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}
"""

    return variables + stylesheet


def inject_global_css() -> None:
    """Inject the NEXORA global stylesheet into the Streamlit application."""

    st.markdown(
        f"<style>{build_global_css()}</style>",
        unsafe_allow_html=True,
    )
