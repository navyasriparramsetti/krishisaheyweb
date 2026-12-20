"""KrishiSahay — Online Agricultural Advisory Platform (Streamlit entry point)."""

from __future__ import annotations

import streamlit as st

from services.database import get_profile, init_db
from services.gemini_client import ask_gemini, resolve_api_key  # noqa: F401
from ui.sections import (
    go_to,
    render_ai_voice_advisory,
    render_crop_recommendations,
    render_dashboard,
    render_disease_id,
    render_fertilizer,
    render_landing,
    render_market_prices,
    render_schemes,
    render_soil_health,
    render_support,
    render_weather,
)
from ui.theme import inject_theme_css, render_brand_sidebar

PAGES: list[str] = [
    "Home",
    "Farmer Dashboard",
    "AI & Voice Advisory",
    "Weather & Rainfall",
    "Crop Recommendations",
    "Soil Health",
    "Fertilizer Schedule",
    "Disease Identification",
    "Government Schemes",
    "Market Prices",
    "Contact & Support",
]


def _on_sidebar_nav() -> None:
    target = st.session_state.get("nav_radio", "Home")
    go_to(target)


def _on_top_nav() -> None:
    target = st.session_state.get("top_jump_select", "Home")
    go_to(target)


def main() -> None:
    st.set_page_config(
        page_title="KrishiSahay | Agricultural Advisory",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    init_db()
    inject_theme_css()

    if "active_page" not in st.session_state:
        st.session_state["active_page"] = "Home"
    if "nav_radio" not in st.session_state:
        st.session_state["nav_radio"] = st.session_state["active_page"]
    if "top_jump_select" not in st.session_state:
        st.session_state["top_jump_select"] = st.session_state["active_page"]

    profile = get_profile()
    api_ready = bool(resolve_api_key())

    with st.sidebar:
        render_brand_sidebar(f"{profile.get('district', 'Karnal')}, {profile.get('state', 'Haryana')}")

        st.radio(
            "Navigation",
            PAGES,
            key="nav_radio",
            label_visibility="collapsed",
            on_change=_on_sidebar_nav,
        )

        st.markdown(
            "<hr style='margin: 16px 0; border: none; border-top: 1px solid rgba(20,40,29,0.09);'/>",
            unsafe_allow_html=True,
        )

        st.caption(
            f"Gemini 2.5 Flash: {'Connected (env)' if api_ready else 'Missing GEMINI_API_KEY'}"
        )

    # Compact mobile/top-bar fallback switcher for narrow screens where sidebar collapses
    top_l, top_r = st.columns([3.0, 1.4])
    with top_l:
        st.markdown(
            "<div style='font-size:12px; color:#64756B; padding-top:8px;'>"
            "KrishiSahay · Online Agricultural Advisory (Gemini 2.5 Flash)"
            "</div>",
            unsafe_allow_html=True,
        )
    with top_r:
        st.selectbox(
            "Jump to section",
            PAGES,
            key="top_jump_select",
            label_visibility="collapsed",
            on_change=_on_top_nav,
        )

    page = st.session_state["active_page"]

    if page == "Home":
        render_landing()
    elif page == "Farmer Dashboard":
        render_dashboard()
    elif page == "AI & Voice Advisory":
        render_ai_voice_advisory()
    elif page == "Weather & Rainfall":
        render_weather()
    elif page == "Crop Recommendations":
        render_crop_recommendations()
    elif page == "Soil Health":
        render_soil_health()
    elif page == "Fertilizer Schedule":
        render_fertilizer()
    elif page == "Disease Identification":
        render_disease_id()
    elif page == "Government Schemes":
        render_schemes()
    elif page == "Market Prices":
        render_market_prices()
    elif page == "Contact & Support":
        render_support()


if __name__ == "__main__":
    main()
