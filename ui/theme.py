"""Unslop design system, Lucide SVG icons, responsive layout helpers, and CSS tokens for KrishiSahay."""

from __future__ import annotations

import base64
import html
import os
from functools import lru_cache

import streamlit as st

ASSETS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")

# Consistent 16/18px Lucide stroke-1.5 SVG paths (no emojis in UI)
_ICONS: dict[str, str] = {
    "sprout": '<path d="M7 20h10"/><path d="M10 20c5.5-2.5.8-6.4 3-10"/><path d="M9.5 9.4c1.1.8 1.8 2.2 2.3 3.7-2 .4-3.5.4-4.8-.3-1.2-.6-2.3-1.9-3-4.2 2.8-.5 4.4 0 5.5.8Z"/><path d="M14.1 6a7 7 0 0 0-1.1 4c1.9-.1 3.3-.6 4.3-1.4 1-1 1.6-2.3 1.7-4.6-2.7.1-4 1-4.9 2Z"/>',
    "home": '<path d="M15 21v-8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v8"/><path d="M3 10a2 2 0 0 1 .709-1.528l7-5.999a2 2 0 0 1 2.582 0l7 5.999A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
    "layout-dashboard": '<rect width="7" height="9" x="3" y="3" rx="1"/><rect width="7" height="5" x="14" y="3" rx="1"/><rect width="7" height="9" x="14" y="12" rx="1"/><rect width="7" height="5" x="3" y="16" rx="1"/>',
    "message-square": '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
    "mic": '<path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" x2="12" y1="19" y2="22"/>',
    "cloud-rain": '<path d="M4 14.899A7 7 0 1 1 15.71 8h1.79a4.5 4.5 0 0 1 2.5 8.242"/><path d="M16 14v6"/><path d="M8 14v6"/><path d="M12 16v6"/>',
    "wheat": '<path d="M2 22 16 8"/><path d="M3.47 12.53 5 11l1.53 1.53a3.5 3.5 0 0 1 0 4.94L5 19l-1.53-1.53a3.5 3.5 0 0 1 0-4.94Z"/><path d="M7.47 8.53 9 7l1.53 1.53a3.5 3.5 0 0 1 0 4.94L9 15l-1.53-1.53a3.5 3.5 0 0 1 0-4.94Z"/><path d="M11.47 4.53 13 3l1.53 1.53a3.5 3.5 0 0 1 0 4.94L13 11l-1.53-1.53a3.5 3.5 0 0 1 0-4.94Z"/><path d="M20 2h2v2a4 4 0 0 1-4 4h-2V6a4 4 0 0 1 4-4Z"/><path d="M11.47 17.47 13 19l-1.53 1.53a3.5 3.5 0 0 1-4.94 0L5 19l1.53-1.53a3.5 3.5 0 0 1 4.94 0Z"/><path d="M15.47 13.47 17 15l-1.53 1.53a3.5 3.5 0 0 1-4.94 0L9 15l1.53-1.53a3.5 3.5 0 0 1 4.94 0Z"/><path d="M19.47 9.47 21 11l-1.53 1.53a3.5 3.5 0 0 1-4.94 0L13 11l1.53-1.53a3.5 3.5 0 0 1 4.94 0Z"/>',
    "layers": '<path d="m12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/><path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65"/><path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65"/>',
    "flask": '<path d="M10 2v7.527a2 2 0 0 1-.211.896L4.72 20.55a1 1 0 0 0 .9 1.45h12.76a1 1 0 0 0 .9-1.45l-5.069-10.127A2 2 0 0 1 14 9.527V2"/><path d="M8.5 2h7"/><path d="M7 16h10"/>',
    "scan-eye": '<path d="M3 7V5a2 2 0 0 1 2-2h2"/><path d="M17 3h2a2 2 0 0 1 2 2v2"/><path d="M21 17v2a2 2 0 0 1-2 2h-2"/><path d="M7 21H5a2 2 0 0 1-2-2v-2"/><circle cx="12" cy="12" r="1"/><path d="M18.944 12.33a1 1 0 0 0 0-.66 7.5 7.5 0 0 0-13.888 0 1 1 0 0 0 0 .66 7.5 7.5 0 0 0 13.888 0"/>',
    "landmark": '<line x1="3" x2="21" y1="22" y2="22"/><line x1="6" x2="6" y1="18" y2="11"/><line x1="10" x2="10" y1="18" y2="11"/><line x1="14" x2="14" y1="18" y2="11"/><line x1="18" x2="18" y1="18" y2="11"/><polygon points="12 2 20 7 4 7"/>',
    "trending-up": '<polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/>',
    "life-buoy": '<circle cx="12" cy="12" r="10"/><path d="m4.93 4.93 4.24 4.24"/><path d="m14.83 9.17 4.24-4.24"/><path d="m14.83 14.83 4.24 4.24"/><path d="m9.17 14.83-4.24 4.24"/><circle cx="12" cy="12" r="4"/>',
    "arrow-right": '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "database": '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5V19A9 3 0 0 0 21 19V5"/><path d="M3 12A9 3 0 0 0 21 12"/>',
    "phone": '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/>',
    "map-pin": '<path d="M20 10c0 4.993-5.539 10.193-7.399 11.799a1 1 0 0 1-1.202 0C9.539 20.193 4 14.993 4 10a8 8 0 0 1 16 0"/><circle cx="12" cy="10" r="3"/>',
}


def icon_svg(name: str, size: int = 18, color: str = "currentColor", title: str | None = None) -> str:
    """Render a consistent Lucide line icon SVG (stroke 1.5)."""
    inner = _ICONS.get(name, _ICONS["sprout"])
    if title:
        a11y = f'role="img" aria-label="{html.escape(title)}"'
        title_el = f"<title>{html.escape(title)}</title>"
    else:
        a11y = 'aria-hidden="true"'
        title_el = ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'style="width:{size}px;height:{size}px;flex-shrink:0;display:inline-block;vertical-align:middle;" '
        f'viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.5" '
        f'stroke-linecap="round" stroke-linejoin="round" {a11y}>{title_el}{inner}</svg>'
    )


@lru_cache(maxsize=8)
def asset_data_uri(filename: str) -> str:
    """Return a base64 data URI for an image stored under assets/."""
    path = os.path.join(ASSETS_DIR, filename)
    if not os.path.isfile(path):
        return ""
    ext = os.path.splitext(filename)[1].lower().lstrip(".")
    mime = "image/webp" if ext == "webp" else f"image/{ext}"
    with open(path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def inject_theme_css() -> None:
    """Inject the Unslop Warm-Beige / Forest-Green / White design system into Streamlit."""
    st.markdown(
        """
<style>
@import url('https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600&family=Instrument+Serif:ital@0;1&family=JetBrains+Mono:wght@400;500&display=swap');

:root {
  --ks-bg: #F7F4EE;
  --ks-surface: #FDFBF7;
  --ks-surface-pure: #FFFFFF;
  --ks-raised: #EFE9DF;
  --ks-ink: #14281D;
  --ks-secondary: #3D5245;
  --ks-muted: #64756B;
  --ks-accent: #1B4332;
  --ks-accent-hover: #133124;
  --ks-leaf: #2E7D4F;
  --ks-leaf-soft: rgba(46, 125, 79, 0.10);
  --ks-hairline: rgba(20, 40, 29, 0.09);
  --ks-hairline-strong: rgba(20, 40, 29, 0.16);
  --ks-positive: #1E7A46;
  --ks-warning: #9A5B13;
  --ks-negative: #B93829;
  --ks-shadow-sm: 0 1px 2px rgba(20, 40, 29, 0.05);
  --ks-shadow-md: 0 8px 24px rgba(20, 40, 29, 0.06);
  --ks-ease: cubic-bezier(0.22, 1, 0.36, 1);
  --ks-font-sans: 'Instrument Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  --ks-font-serif: 'Instrument Serif', Georgia, serif;
  --ks-font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, monospace;
}

/* Base app shell */
.stApp {
  background-color: var(--ks-bg);
  color: var(--ks-ink);
  font-family: var(--ks-font-sans);
}

html, body, [class*="css"] {
  font-family: var(--ks-font-sans);
  color: var(--ks-ink);
}

/* Keep Streamlit toolbar unobtrusive while preserving sidebar toggle */
[data-testid="stToolbar"] {
  opacity: 0.72;
}
[data-testid="stDecoration"] {
  display: none;
}
footer {
  visibility: hidden;
}

.block-container {
  padding-top: 3.75rem !important;
  padding-bottom: 48px !important;
  max-width: 1440px !important;
}

/* Sidebar styling (256px quiet warm ledger rail) */
[data-testid="stSidebar"] {
  background-color: #EFE9DF !important;
  border-inline-end: 1px solid var(--ks-hairline) !important;
}
[data-testid="stSidebar"] .block-container {
  padding-top: 20px !important;
}

/* Typography scale */
h1, h2, h3, h4 {
  color: var(--ks-ink) !important;
  font-family: var(--ks-font-sans);
  font-weight: 500 !important;
  letter-spacing: -0.015em;
}
p, li {
  color: var(--ks-secondary);
  line-height: 1.55;
}

.ks-num {
  font-variant-numeric: tabular-nums;
}

/* Entrance animation (single subtle fade + 8px rise) */
@keyframes ksFadeRise {
  from {
    opacity: 0;
    transform: translateY(8px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.ks-enter {
  animation: ksFadeRise 340ms var(--ks-ease) both;
}

@media (prefers-reduced-motion: reduce) {
  .ks-enter {
    animation: none !important;
  }
  * {
    transition-duration: 0.01ms !important;
  }
}

/* Focus visibility for keyboard users */
:where(button, a, input, select, textarea, [tabindex]):focus-visible {
  outline: 2px solid var(--ks-accent) !important;
  outline-offset: 2px !important;
}

/* Streamlit Buttons & Form Submit Buttons: crisp 8px radius, forest green primary, hairline secondary */
.stButton > button,
[data-testid="stFormSubmitButton"] > button {
  min-height: 40px;
  border-radius: 8px !important;
  font-weight: 500 !important;
  font-size: 14px !important;
  padding: 8px 16px !important;
  border: 1px solid var(--ks-hairline-strong) !important;
  background-color: var(--ks-surface-pure) !important;
  color: var(--ks-ink) !important;
  box-shadow: var(--ks-shadow-sm) !important;
  transition: background-color 150ms var(--ks-ease), border-color 150ms var(--ks-ease), transform 120ms var(--ks-ease) !important;
}
.stButton > button:hover:not(:disabled),
[data-testid="stFormSubmitButton"] > button:hover:not(:disabled) {
  background-color: var(--ks-raised) !important;
  border-color: rgba(20, 40, 29, 0.28) !important;
}
.stButton > button:active:not(:disabled),
[data-testid="stFormSubmitButton"] > button:active:not(:disabled) {
  transform: scale(0.98);
}
.stButton > button[kind="primary"],
[data-testid="stFormSubmitButton"] > button[kind="primary"],
[data-testid="stFormSubmitButton"] > button[kind="primaryFormSubmit"],
button[data-testid="stBaseButton-primary"],
button[data-testid="stBaseButton-primaryFormSubmit"] {
  background-color: var(--ks-accent) !important;
  color: #FFFFFF !important;
  border-color: var(--ks-accent) !important;
}
.stButton > button[kind="primary"]:hover:not(:disabled),
[data-testid="stFormSubmitButton"] > button[kind="primary"]:hover:not(:disabled),
[data-testid="stFormSubmitButton"] > button[kind="primaryFormSubmit"]:hover:not(:disabled),
button[data-testid="stBaseButton-primary"]:hover:not(:disabled),
button[data-testid="stBaseButton-primaryFormSubmit"]:hover:not(:disabled) {
  background-color: var(--ks-accent-hover) !important;
  border-color: var(--ks-accent-hover) !important;
}
.stButton > button[kind="primary"] *,
[data-testid="stFormSubmitButton"] > button[kind="primary"] *,
[data-testid="stFormSubmitButton"] > button[kind="primaryFormSubmit"] *,
button[data-testid="stBaseButton-primary"] *,
button[data-testid="stBaseButton-primaryFormSubmit"] * {
  color: #FFFFFF !important;
}

/* Sidebar nav radio styling */
[data-testid="stSidebar"] .stRadio > div {
  gap: 4px !important;
}
[data-testid="stSidebar"] .stRadio label {
  min-height: 36px;
  padding: 6px 12px !important;
  border-radius: 8px !important;
  border: 1px solid transparent;
  transition: background-color 140ms var(--ks-ease), border-color 140ms var(--ks-ease);
}
[data-testid="stSidebar"] .stRadio label:hover {
  background-color: rgba(253, 251, 247, 0.65);
}
[data-testid="stSidebar"] .stRadio label:has(input:checked) {
  background-color: var(--ks-surface-pure) !important;
  border-color: var(--ks-hairline-strong) !important;
  box-shadow: var(--ks-shadow-sm);
}

/* Inputs, textareas, selects */
.stTextInput input,
.stTextArea textarea,
.stNumberInput input,
[data-baseweb="select"] > div {
  background-color: var(--ks-surface-pure) !important;
  border: 1px solid var(--ks-hairline-strong) !important;
  border-radius: 8px !important;
  color: var(--ks-ink) !important;
}
.stTextInput input:focus,
.stTextArea textarea:focus {
  border-color: var(--ks-accent) !important;
  box-shadow: 0 0 0 1px var(--ks-accent) !important;
}

/* Tabs */
[data-baseweb="tab-list"] {
  gap: 8px;
  border-bottom: 1px solid var(--ks-hairline);
}
[data-baseweb="tab"] {
  border-radius: 8px 8px 0 0 !important;
  font-size: 14px !important;
  font-weight: 500 !important;
  color: var(--ks-muted) !important;
  padding: 8px 16px !important;
}
[aria-selected="true"][data-baseweb="tab"] {
  color: var(--ks-accent) !important;
}

/* Expanders & containers */
[data-testid="stExpander"] {
  background-color: var(--ks-surface) !important;
  border: 1px solid var(--ks-hairline) !important;
  border-radius: 12px !important;
}

/* Brand bar */
.ks-brand {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 4px 0 12px 0;
}
.ks-brand-mark {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  background-color: var(--ks-accent);
  color: #FFFFFF;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.ks-brand-name {
  font-size: 17px;
  font-weight: 600;
  color: var(--ks-ink);
  line-height: 1.1;
}
.ks-brand-sub {
  font-size: 12px;
  color: var(--ks-muted);
  line-height: 1.2;
}

/* Top page header */
.ks-page-header {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  justify-content: space-between;
  gap: 16px;
  padding-bottom: 16px;
  margin-bottom: 24px;
  border-bottom: 1px solid var(--ks-hairline);
}
.stMarkdown h1.ks-page-title,
h1.ks-page-title {
  font-family: var(--ks-font-serif) !important;
  font-size: clamp(1.75rem, 1.35rem + 1.1vw, 2.35rem) !important;
  font-weight: 400 !important;
  line-height: 1.1 !important;
  color: var(--ks-ink) !important;
  margin: 0 !important;
}
.ks-page-desc {
  font-size: 14px;
  color: var(--ks-secondary);
  margin: 6px 0 0 0;
  max-width: 44rem;
}
.ks-status-pill {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 6px 12px;
  border-radius: 8px;
  background-color: var(--ks-surface);
  border: 1px solid var(--ks-hairline);
  font-size: 13px;
  color: var(--ks-secondary);
  font-family: var(--ks-font-mono);
}
.ks-dot {
  width: 8px;
  height: 8px;
  border-radius: 999px;
  background-color: var(--ks-leaf);
  display: inline-block;
}
.ks-dot-muted {
  background-color: var(--ks-warning);
}

/* Hero Scene Card (Edge-to-edge scene inside warm frame, calm left scrim for copy) */
.ks-hero {
  position: relative;
  border-radius: 16px;
  overflow: hidden;
  border: 1px solid var(--ks-hairline);
  background-color: var(--ks-surface);
  min-height: 440px;
  display: flex;
  align-items: center;
  margin-bottom: 24px;
  box-shadow: var(--ks-shadow-md);
}
.ks-hero-bg {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  object-position: right center;
}
.ks-hero-scrim {
  position: absolute;
  inset: 0;
  background: linear-gradient(
    90deg,
    rgba(247, 244, 238, 0.97) 0%,
    rgba(247, 244, 238, 0.91) 42%,
    rgba(247, 244, 238, 0.35) 70%,
    rgba(247, 244, 238, 0.04) 100%
  );
}
.ks-hero-inner {
  position: relative;
  z-index: 2;
  padding: 48px 48px 44px 48px;
  max-width: 600px;
}
.ks-hero-kicker {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-family: var(--ks-font-mono);
  font-size: 12px;
  color: var(--ks-accent);
  background-color: rgba(253, 251, 247, 0.9);
  border: 1px solid var(--ks-hairline);
  border-left: 3px solid var(--ks-leaf);
  padding: 4px 10px;
  border-radius: 6px;
  margin-bottom: 16px;
}
.stMarkdown h1.ks-hero-title,
h1.ks-hero-title {
  font-family: var(--ks-font-serif) !important;
  font-size: clamp(2.15rem, 1.5rem + 2.4vw, 3.6rem) !important;
  font-weight: 400 !important;
  line-height: 1.04 !important;
  letter-spacing: -0.02em !important;
  color: var(--ks-ink) !important;
  margin: 0 0 16px 0 !important;
}
.ks-hero-sub {
  font-size: 16px;
  line-height: 1.55;
  color: var(--ks-secondary);
  margin: 0 0 24px 0;
  max-width: 34rem;
}

/* Ledger cards & stat tiles */
.ks-card {
  background-color: var(--ks-surface);
  border: 1px solid var(--ks-hairline);
  border-radius: 12px;
  padding: 20px 24px;
  box-shadow: var(--ks-shadow-sm);
  margin-bottom: 16px;
}
.ks-card-accent {
  border-left: 3px solid var(--ks-leaf);
}
.ks-card-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px 12px;
  margin-bottom: 10px;
}
.stMarkdown h2.ks-card-title,
h2.ks-card-title {
  display: inline-flex !important;
  align-items: center !important;
  gap: 8px !important;
  font-size: 16px !important;
  font-weight: 500 !important;
  line-height: 1.3 !important;
  color: var(--ks-ink) !important;
  margin: 0 !important;
  padding: 0 !important;
}
.ks-card-meta {
  font-family: var(--ks-font-mono);
  font-size: 12px;
  color: var(--ks-muted);
}
.ks-stat-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
  margin-bottom: 24px;
}
.ks-stat-card {
  background-color: var(--ks-surface);
  border: 1px solid var(--ks-hairline);
  border-radius: 12px;
  padding: 20px;
  box-shadow: var(--ks-shadow-sm);
}
.ks-stat-label {
  font-size: 13px;
  color: var(--ks-muted);
  margin-bottom: 8px;
}
.ks-stat-value {
  font-size: 28px;
  font-weight: 500;
  line-height: 1.05;
  color: var(--ks-ink);
  font-variant-numeric: tabular-nums;
  margin-bottom: 6px;
}
.ks-stat-delta {
  font-size: 12px;
  font-family: var(--ks-font-mono);
  color: var(--ks-leaf);
}

/* Feature grid */
.ks-feature-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
  margin-top: 8px;
  margin-bottom: 24px;
}
.ks-feature-card {
  background-color: var(--ks-surface);
  border: 1px solid var(--ks-hairline);
  border-radius: 12px;
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  transition: border-color 160ms var(--ks-ease), background-color 160ms var(--ks-ease);
}
.ks-feature-card:hover {
  border-color: var(--ks-hairline-strong);
  background-color: var(--ks-surface-pure);
}
.ks-icon-box {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  background-color: var(--ks-raised);
  color: var(--ks-accent);
  display: inline-flex;
  align-items: center;
  justify-content: center;
}
.stMarkdown h3.ks-feature-title,
h3.ks-feature-title {
  font-size: 15px !important;
  font-weight: 500 !important;
  line-height: 1.3 !important;
  color: var(--ks-ink) !important;
  margin: 4px 0 0 0 !important;
  padding: 0 !important;
}
.ks-feature-body {
  font-size: 13px;
  color: var(--ks-secondary);
  line-height: 1.5;
  margin: 0;
}

/* Responsive semantic tables */
.ks-table-wrap {
  display: block;
  width: 100%;
  max-width: 100%;
  overflow-x: auto;
  -webkit-overflow-scrolling: touch;
  border: 1px solid var(--ks-hairline);
  border-radius: 12px;
  background-color: var(--ks-surface-pure);
  margin-bottom: 16px;
}
.ks-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13.5px;
  font-variant-numeric: tabular-nums;
}
.ks-table thead th {
  position: sticky;
  top: 0;
  background-color: var(--ks-raised);
  color: var(--ks-ink);
  font-weight: 500;
  text-align: left;
  padding: 12px 16px;
  border-bottom: 1px solid var(--ks-hairline);
  white-space: nowrap;
}
.ks-table tbody td {
  padding: 12px 16px;
  border-bottom: 1px solid var(--ks-hairline);
  color: var(--ks-secondary);
  vertical-align: top;
}
.ks-table tbody tr:last-child td {
  border-bottom: none;
}
.ks-table tbody tr:hover td {
  background-color: rgba(239, 233, 223, 0.42);
}

/* Status badges (quiet, crisp, non-glowing) */
.ks-tag {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 6px;
  font-size: 12px;
  font-family: var(--ks-font-mono);
  background-color: var(--ks-raised);
  color: var(--ks-ink);
  border: 1px solid var(--ks-hairline);
}
.ks-tag-good {
  background-color: rgba(30, 122, 70, 0.10);
  color: #165B34;
  border-color: rgba(30, 122, 70, 0.22);
}
.ks-tag-warn {
  background-color: rgba(154, 91, 19, 0.10);
  color: #7A460B;
  border-color: rgba(154, 91, 19, 0.22);
}
.ks-tag-alert {
  background-color: rgba(185, 56, 41, 0.10);
  color: #8F271B;
  border-color: rgba(185, 56, 41, 0.22);
}

/* Photo frame */
.ks-photo-frame {
  border-radius: 12px;
  overflow: hidden;
  border: 1px solid var(--ks-hairline);
  background-color: var(--ks-surface);
}
.ks-photo-frame img {
  display: block;
  width: 100%;
  height: auto;
  aspect-ratio: 4 / 3;
  object-fit: cover;
}
.ks-photo-caption {
  padding: 10px 14px;
  font-size: 12px;
  color: var(--ks-muted);
  border-top: 1px solid var(--ks-hairline);
}

/* Tablet breakpoint (<= 1024px) */
@media (max-width: 1024px) {
  .ks-stat-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .ks-feature-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .ks-hero-inner {
    padding: 36px 28px;
  }
}

/* Mobile breakpoint (<= 640px) */
@media (max-width: 640px) {
  .block-container {
    padding-left: 16px !important;
    padding-right: 16px !important;
    padding-top: 3.5rem !important;
  }
  [data-testid="stHorizontalBlock"] {
    flex-direction: column !important;
    gap: 12px !important;
  }
  [data-testid="stHorizontalBlock"] > [data-testid="column"] {
    width: 100% !important;
    flex: 1 1 100% !important;
  }
  .ks-stat-grid,
  .ks-feature-grid {
    grid-template-columns: 1fr;
  }
  .ks-hero {
    min-height: 0;
    flex-direction: column;
    align-items: stretch;
  }
  .ks-hero-bg {
    position: relative;
    height: 184px;
    width: 100%;
    object-position: center center;
  }
  .ks-hero-scrim {
    display: none;
  }
  .ks-hero-inner {
    padding: 20px;
    background-color: var(--ks-surface);
  }
}
</style>
        """,
        unsafe_allow_html=True,
    )


def render_page_header(title: str, subtitle: str, status_label: str, online: bool = True) -> None:
    """Render a consistent top-of-section editorial header with live engine status."""
    dot_cls = "ks-dot" if online else "ks-dot ks-dot-muted"
    st.markdown(
        f"""
<header class="ks-page-header ks-enter">
  <div>
    <h1 class="ks-page-title">{html.escape(title)}</h1>
    <p class="ks-page-desc">{html.escape(subtitle)}</p>
  </div>
  <div class="ks-status-pill">
    <span class="{dot_cls}" aria-hidden="true"></span>
    <span>{html.escape(status_label)}</span>
  </div>
</header>
        """,
        unsafe_allow_html=True,
    )


def render_brand_sidebar(subtitle: str = "Agricultural Advisory") -> None:
    """Render the flat KrishiSahay mark and title in the sidebar."""
    svg = icon_svg("sprout", size=18, color="#FFFFFF")
    st.markdown(
        f"""
<div class="ks-brand">
  <div class="ks-brand-mark">{svg}</div>
  <div>
    <div class="ks-brand-name">KrishiSahay</div>
    <div class="ks-brand-sub">{html.escape(subtitle)}</div>
  </div>
</div>
        """,
        unsafe_allow_html=True,
    )


def render_stat_grid(items: list[dict[str, str]]) -> None:
    """Render 4 compact stat cards (label, value, reference delta) in a responsive grid."""
    cards_html = []
    for item in items:
        cards_html.append(
            f"""
<div class="ks-stat-card">
  <div class="ks-stat-label">{html.escape(item['label'])}</div>
  <div class="ks-stat-value">{html.escape(item['value'])}</div>
  <div class="ks-stat-delta">{html.escape(item['delta'])}</div>
</div>
            """
        )
    st.markdown(
        f'<div class="ks-stat-grid ks-enter">{"".join(cards_html)}</div>',
        unsafe_allow_html=True,
    )


def render_card(title: str, body_html: str, icon_name: str = "sprout", meta: str = "", accent: bool = False) -> None:
    """Render a structured card with a Lucide icon, clean title, and optional meta."""
    cls = "ks-card ks-card-accent ks-enter" if accent else "ks-card ks-enter"
    svg = icon_svg(icon_name, size=16, color="#3D5245")
    meta_html = f'<span class="ks-card-meta">{html.escape(meta)}</span>' if meta else ""
    st.markdown(
        f"""
<section class="{cls}">
  <div class="ks-card-head">
    <h2 class="ks-card-title">{svg}<span>{html.escape(title)}</span></h2>
    {meta_html}
  </div>
  <div>{body_html}</div>
</section>
        """,
        unsafe_allow_html=True,
    )
