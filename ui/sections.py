"""Section renderers for all redesigned KrishiSahay modules (Online Gemini AI only)."""

from __future__ import annotations

import html
from typing import Any

import altair as alt
import pandas as pd
import streamlit as st
from streamlit_mic_recorder import mic_recorder

from services.agri_reference import (
    CROP_FERTILIZER_STANDARDS,
    GOV_SCHEMES,
    MSP_REFERENCE,
    calculate_fertilizer_bags,
    evaluate_soil_metrics,
    fetch_agmarknet_prices,
)
from services.database import (
    get_profile,
    get_query_count,
    get_recent_queries,
    get_soil_logs,
    get_support_tickets,
    log_query,
    save_profile,
    save_soil_log,
    save_support_ticket,
)
from services.gemini_client import (
    GeminiConnectionError,
    analyze_crop_disease,
    ask_agronomy_chat,
    ask_gemini,
)
from services.voice_io import speak_text, speech_to_text
from services.weather import INDIAN_AGRI_HUBS, fetch_weather_forecast
from ui.theme import (
    asset_data_uri,
    icon_svg,
    render_card,
    render_page_header,
    render_stat_grid,
)


def go_to(page: str) -> None:
    """Callback to switch active page cleanly before widget re-instantiation."""
    st.session_state["active_page"] = page
    st.session_state["nav_radio"] = page
    st.session_state["top_jump_select"] = page


@st.cache_data(ttl=1800, show_spinner=False)
def cached_weather(lat: float, lon: float) -> tuple[dict[str, Any] | None, str]:
    try:
        return fetch_weather_forecast(lat, lon), ""
    except Exception as exc:
        return None, str(exc)


def _hub_coords_for_profile(profile: dict[str, Any]) -> tuple[str, float, float]:
    district = (profile.get("district") or "").lower()
    for label, coords in INDIAN_AGRI_HUBS.items():
        if district and district in label.lower():
            return label, float(coords["lat"]), float(coords["lon"])
    first = "Karnal, Haryana"
    return first, INDIAN_AGRI_HUBS[first]["lat"], INDIAN_AGRI_HUBS[first]["lon"]


def _region_hint(profile: dict[str, Any]) -> str:
    district = profile.get("district", "")
    state = profile.get("state", "")
    return ", ".join(part for part in (district, state) if part)


# ---------------------------------------------------------------------------
# 1. Landing Page
# ---------------------------------------------------------------------------
def render_landing() -> None:
    hero_uri = asset_data_uri("hero-farmland.webp")
    soil_uri = asset_data_uri("soil-crop-study.webp")
    profile = get_profile()

    bg_img = (
        f'<img class="ks-hero-bg" src="{hero_uri}" alt="Terraced Indian wheat and mustard fields at sunrise" />'
        if hero_uri
        else ""
    )

    st.markdown(
        f"""
<section class="ks-hero ks-enter" aria-label="KrishiSahay overview">
  {bg_img}
  <div class="ks-hero-scrim" aria-hidden="true"></div>
  <div class="ks-hero-inner">
    <div class="ks-hero-kicker">
      <span class="ks-dot" aria-hidden="true"></span>
      <span>Online Agricultural AI · Gemini 2.5 Flash</span>
    </div>
    <h1 class="ks-hero-title">Field-ready crop guidance, tailored to your crop</h1>
    <p class="ks-hero-sub">
      Ask crop-specific farming questions by text or voice, track 7-day rainfall and soil health,
      identify crop diseases from photos, and check mandi rates and government schemes in one place.
    </p>
  </div>
</section>
        """,
        unsafe_allow_html=True,
    )

    cta1, cta2, _ = st.columns([1.8, 2.1, 4.1])
    with cta1:
        st.button(
            "Ask KrishiSahay",
            type="primary",
            width="stretch",
            key="hero_cta_ask",
            on_click=go_to,
            args=("AI & Voice Advisory",),
        )
    with cta2:
        st.button(
            "Open Farmer Dashboard",
            width="stretch",
            key="hero_cta_dash",
            on_click=go_to,
            args=("Farmer Dashboard",),
        )

    st.markdown("<div style='height: 12px'></div>", unsafe_allow_html=True)
    render_card(
        "Quick Field Advisory",
        "<p style='margin:0; font-size:14px; color:#3D5245;'>Ask any crop, pest, disease, soil, or irrigation question directly through Gemini 2.5 Flash.</p>",
        icon_name="message-square",
        meta="Live Gemini AI",
        accent=True,
    )

    quick_q = st.text_input(
        "Enter an agricultural question",
        placeholder="e.g. How to control shoot and fruit borer in brinjal?",
        key="landing_quick_query",
    )

    if st.button("Get AI Answer", type="primary", key="landing_quick_submit"):
        if not quick_q.strip():
            st.warning("Please enter a farming question.")
        else:
            with st.spinner("Generating crop-specific guidance with Gemini AI..."):
                try:
                    reply, detected_crop = ask_agronomy_chat(
                        quick_q,
                        history=[],
                        active_crop="",
                        region_hint=_region_hint(profile),
                    )
                    if detected_crop:
                        st.caption(f"Crop focus: {detected_crop}")
                    st.markdown("**Gemini 2.5 Flash Advisory**")
                    st.write(reply)
                    log_query(quick_q, "Online (Gemini 2.5 Flash)", "", reply, source="landing")
                except GeminiConnectionError as exc:
                    st.error(str(exc))

    st.markdown("<div style='height: 16px'></div>", unsafe_allow_html=True)

    features = [
        ("mic", "Voice & Text Advisory", "Multi-turn crop-specific chat and voice Q&A powered by Gemini 2.5 Flash with spoken playback.", "AI & Voice Advisory"),
        ("cloud-rain", "Weather & Rainfall", "Live 7-day temperature, precipitation, wind, and evapotranspiration forecasts by agricultural hub.", "Weather & Rainfall"),
        ("wheat", "Crop Recommendations", "Season, soil type, and irrigation-aware crop planning tailored for Kharif, Rabi, and Zaid.", "Crop Recommendations"),
        ("layers", "Soil Health Monitor", "Track Soil Health Card pH, organic carbon, and N-P-K reserves with local history saved.", "Soil Health"),
        ("scan-eye", "Disease Identification", "Upload a leaf or crop photo for visual Gemini diagnosis alongside preventive field steps.", "Disease Identification"),
        ("trending-up", "Schemes & Mandi Rates", "Check GoI MSP schedules, Agmarknet mandi feeds, and PM-KISAN / PMFBY eligibility.", "Market Prices"),
    ]

    st.markdown("### Platform Modules")
    cols = st.columns(3)
    for idx, (ico, title, desc, target_page) in enumerate(features):
        with cols[idx % 3]:
            svg = icon_svg(ico, size=18, color="#1B4332")
            st.markdown(
                f"""
<div class="ks-feature-card">
  <div class="ks-icon-box">{svg}</div>
  <h3 class="ks-feature-title">{html.escape(title)}</h3>
  <p class="ks-feature-body">{html.escape(desc)}</p>
</div>
                """,
                unsafe_allow_html=True,
            )
            st.button(
                f"Open {title}",
                key=f"landing_open_{idx}",
                width="stretch",
                on_click=go_to,
                args=(target_page,),
            )

    if soil_uri:
        st.markdown("<div style='height: 16px'></div>", unsafe_allow_html=True)
        left_ed, right_ed = st.columns([1.3, 1.0])
        with left_ed:
            render_card(
                f"Active Farm Profile: {profile.get('district', 'Karnal')}, {profile.get('state', 'Haryana')}",
                (
                    f"<p style='margin:0 0 10px 0;'>Registered crops: <strong>{html.escape(str(profile.get('primary_crops', 'Wheat, Mustard')))}</strong> "
                    f"across <span class='ks-num'><strong>{profile.get('land_acres', 3.5):.1f} acres</strong></span>.</p>"
                    "<p style='margin:0; font-size:13px; color:#64756B;'>Update your district, acreage, and crop mix in the Farmer Dashboard to personalize weather and fertilizer dosage outputs.</p>"
                ),
                icon_name="map-pin",
                meta="Local SQLite",
            )
        with right_ed:
            st.markdown(
                f"""
<figure class="ks-photo-frame" style="margin:0;">
  <img src="{soil_uri}" alt="Healthy crop leaves beside rich dark soil sample on natural linen" />
  <figcaption class="ks-photo-caption">Soil Health Card tracking and leaf diagnostics integrated with ICAR thresholds</figcaption>
</figure>
                """,
                unsafe_allow_html=True,
            )


# ---------------------------------------------------------------------------
# 2. Farmer Dashboard
# ---------------------------------------------------------------------------
def render_dashboard() -> None:
    profile = get_profile()
    hub_label, lat, lon = _hub_coords_for_profile(profile)
    weather_data, weather_err = cached_weather(lat, lon)
    soil_logs = get_soil_logs(limit=10)
    recent_queries = get_recent_queries(limit=8)
    total_queries = get_query_count()

    render_page_header(
        "Farmer Dashboard",
        f"Field summary for {profile.get('district', 'Karnal')}, {profile.get('state', 'Haryana')} ({profile.get('land_acres', 3.5):.1f} acres).",
        "Live Weather + Gemini AI" if weather_data else "Weather Feed Unavailable",
        online=bool(weather_data),
    )

    temp_str = f"{weather_data['current']['temp_c']} C" if weather_data else "Unavailable"
    rain_str = f"{weather_data['total_7d_rain_mm']} mm" if weather_data else "Unavailable"
    rain_delta = f"7-day outlook · {hub_label.split(',')[0]}" if weather_data else (weather_err[:36] or "Connection error")

    render_stat_grid(
        [
            {"label": "Current Temperature", "value": temp_str, "delta": weather_data["current"]["condition"] if weather_data else "Check connection"},
            {"label": "7-Day Expected Rain", "value": rain_str, "delta": rain_delta},
            {"label": "Saved AI Advisories", "value": str(total_queries), "delta": "Processed via Gemini AI"},
            {"label": "Recorded Soil Tests", "value": str(len(soil_logs)), "delta": "Stored in local SQLite"},
        ]
    )

    main_col, side_col = st.columns([1.8, 1.0])

    with main_col:
        st.subheader("7-Day Rainfall & Temperature Outlook")
        if weather_data and weather_data["daily"]:
            df_w = pd.DataFrame(weather_data["daily"])
            rain_bars = (
                alt.Chart(df_w)
                .mark_bar(color="#2E7D4F", cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
                .encode(
                    x=alt.X("date:T", title="Date", axis=alt.Axis(format="%b %d", labelAngle=0)),
                    y=alt.Y("rain_mm:Q", title="Rainfall (mm)"),
                    tooltip=["date:T", "condition", "rain_mm", "temp_max", "temp_min"],
                )
                .properties(height=280)
                .configure_view(strokeWidth=0)
                .configure_axis(gridColor="rgba(20,40,29,0.08)", labelColor="#3D5245", titleColor="#3D5245")
            )
            st.altair_chart(rain_bars, width="stretch")
        else:
            st.warning("Live weather chart is unavailable. Check internet access on Weather & Rainfall.")

        st.subheader("Recent Advisory History")
        if recent_queries:
            rows_html = "".join(
                f"<tr><td>{html.escape(r['created_at'])}</td>"
                f"<td>{html.escape(r['query'][:90])}</td>"
                f"<td><span class='ks-tag'>{html.escape(r['mode'])}</span></td></tr>"
                for r in recent_queries
            )
            st.markdown(
                f"""
<div class="ks-table-wrap" role="region" aria-label="Recent advisory queries" tabindex="0">
  <table class="ks-table">
    <thead><tr><th scope="col">Time</th><th scope="col">Question</th><th scope="col">Engine</th></tr></thead>
    <tbody>{rows_html}</tbody>
  </table>
</div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                "<div class='ks-card'><p style='margin:0;'>No saved queries yet. Ask a question in AI &amp; Voice Advisory to log your field history.</p></div>",
                unsafe_allow_html=True,
            )

    with side_col:
        st.subheader("Farm Profile Settings")
        with st.form("profile_form"):
            f_name = st.text_input("Farmer / Farm Name", value=profile.get("farmer_name", "Farmer Profile"))
            f_district = st.text_input("District", value=profile.get("district", "Karnal"))
            f_state = st.text_input("State", value=profile.get("state", "Haryana"))
            f_crops = st.text_input("Primary Crops", value=profile.get("primary_crops", "Wheat, Mustard, Potato"))
            f_acres = st.number_input("Cultivated Area (acres)", min_value=0.25, max_value=500.0, value=float(profile.get("land_acres", 3.5)), step=0.25)
            saved = st.form_submit_button("Save Profile", type="primary", width="stretch")
            if saved:
                save_profile(f_name, f_district, f_state, f_crops, f_acres)
                st.success("Farm profile updated.")
                st.rerun()

        st.subheader("Quick Actions")
        st.button("Ask AI or Voice Question", width="stretch", on_click=go_to, args=("AI & Voice Advisory",))
        st.button("Log Soil Health Card", width="stretch", on_click=go_to, args=("Soil Health",))
        st.button("Check Crop Disease Photo", width="stretch", on_click=go_to, args=("Disease Identification",))


# ---------------------------------------------------------------------------
# 3. AI & Voice Advisory (Online-only, crop-isolated multi-turn Gemini chat)
# ---------------------------------------------------------------------------
def render_ai_voice_advisory() -> None:
    profile = get_profile()
    render_page_header(
        "AI & Voice Advisory",
        "Ask crop-specific farming questions by text or voice. Maintains multi-turn conversation context strictly for the crop you specify.",
        "Online · Gemini 2.5 Flash",
        online=True,
    )

    if "chat_messages" not in st.session_state:
        st.session_state["chat_messages"] = []
    if "active_chat_crop" not in st.session_state:
        st.session_state["active_chat_crop"] = ""
    if "voice_chat_messages" not in st.session_state:
        st.session_state["voice_chat_messages"] = []
    if "active_voice_crop" not in st.session_state:
        st.session_state["active_voice_crop"] = ""

    tab_text, tab_voice = st.tabs(["AI Chat Advisory", "Voice Assistant"])

    with tab_text:
        top_bar_l, top_bar_r = st.columns([2.2, 1.0])
        with top_bar_l:
            crop_badge = st.session_state["active_chat_crop"] or "Auto-detected from your question"
            st.markdown(
                f"<div class='ks-card' style='padding:12px 16px; margin-bottom:12px;'>"
                f"<span class='ks-card-meta'>Active crop context:</span> "
                f"<strong>{html.escape(crop_badge)}</strong>"
                f"</div>",
                unsafe_allow_html=True,
            )
        with top_bar_r:
            if st.button("New Conversation", key="clear_chat_btn", width="stretch"):
                st.session_state["chat_messages"] = []
                st.session_state["active_chat_crop"] = ""
                st.rerun()

        for msg in st.session_state["chat_messages"]:
            with st.chat_message(msg["role"]):
                st.write(msg["content"])

        user_query = st.text_area(
            "Ask your agriculture question",
            placeholder="e.g. What are the main pests and fertilizer schedule for Brinjal?",
            height=104,
            key="main_text_query",
        )

        if st.button("Get Answer", type="primary", key="main_text_submit"):
            if not user_query.strip():
                st.warning("Please enter your question.")
            else:
                with st.spinner("Consulting Gemini 2.5 Flash..."):
                    try:
                        reply, updated_crop = ask_agronomy_chat(
                            user_query,
                            history=st.session_state["chat_messages"],
                            active_crop=st.session_state["active_chat_crop"],
                            region_hint=_region_hint(profile),
                        )
                        st.session_state["active_chat_crop"] = updated_crop
                        st.session_state["chat_messages"].append({"role": "user", "content": user_query.strip()})
                        st.session_state["chat_messages"].append({"role": "assistant", "content": reply})
                        log_query(user_query, "Online (Gemini 2.5 Flash)", "", reply, source="text")
                        st.rerun()
                    except GeminiConnectionError as exc:
                        st.error(str(exc))

    with tab_voice:
        v_l, v_r = st.columns([2.2, 1.0])
        with v_l:
            v_badge = st.session_state["active_voice_crop"] or "Auto-detected from your speech or text"
            st.markdown(
                f"<div class='ks-card' style='padding:12px 16px; margin-bottom:12px;'>"
                f"<span class='ks-card-meta'>Voice crop context:</span> "
                f"<strong>{html.escape(v_badge)}</strong>"
                f"</div>",
                unsafe_allow_html=True,
            )
        with v_r:
            if st.button("Reset Voice Chat", key="clear_voice_btn", width="stretch"):
                st.session_state["voice_chat_messages"] = []
                st.session_state["active_voice_crop"] = ""
                st.session_state["voice_transcript"] = ""
                st.session_state["ks_voice_text"] = ""
                st.rerun()

        audio = mic_recorder(
            start_prompt="Start Recording",
            stop_prompt="Stop Recording",
            format="wav",
            key="ks_main_recorder",
        )

        if audio and audio.get("bytes"):
            st.audio(audio["bytes"])
            # The recorder returns the same clip on every rerun: transcribe it only once.
            if audio.get("id") != st.session_state.get("last_audio_id"):
                st.session_state["last_audio_id"] = audio.get("id")
                spoken_text, err = speech_to_text(audio["bytes"])
                if spoken_text:
                    st.session_state["voice_transcript"] = spoken_text
                    st.session_state["ks_voice_text"] = spoken_text
                    st.success(f"Recognized speech: {spoken_text}")
                elif err:
                    st.error(err)

        voice_query = st.text_area(
            "Spoken or typed question",
            placeholder="Record your voice above or type a crop question here",
            height=96,
            key="ks_voice_text",
        )

        if st.button("Get Spoken Answer", type="primary", key="ks_voice_submit"):
            if not voice_query.strip():
                st.warning("Please record or enter your question.")
            else:
                with st.spinner("Generating Gemini AI response..."):
                    try:
                        ai_answer, updated_crop = ask_agronomy_chat(
                            voice_query,
                            history=st.session_state["voice_chat_messages"],
                            active_crop=st.session_state["active_voice_crop"],
                            region_hint=_region_hint(profile),
                        )
                        st.session_state["active_voice_crop"] = updated_crop
                        st.session_state["voice_chat_messages"].append({"role": "user", "content": voice_query.strip()})
                        st.session_state["voice_chat_messages"].append({"role": "assistant", "content": ai_answer})
                        log_query(voice_query, "Online (Gemini 2.5 Flash)", "", ai_answer, source="voice")

                        st.subheader("AI Answer")
                        st.write(ai_answer)

                        try:
                            audio_path = speak_text(ai_answer)
                            st.audio(audio_path)
                        except Exception as exc:
                            st.warning(f"Audio playback could not be generated: {exc}")
                    except GeminiConnectionError as exc:
                        st.error(str(exc))

        if st.session_state["voice_chat_messages"]:
            st.subheader("Voice Conversation History")
            for msg in st.session_state["voice_chat_messages"]:
                with st.chat_message(msg["role"]):
                    st.write(msg["content"])


# ---------------------------------------------------------------------------
# 4. Weather Forecasts & Rainfall
# ---------------------------------------------------------------------------
def render_weather() -> None:
    profile = get_profile()
    default_hub, _, _ = _hub_coords_for_profile(profile)
    hub_names = list(INDIAN_AGRI_HUBS.keys())
    default_idx = hub_names.index(default_hub) if default_hub in hub_names else 0

    col_sel, col_custom = st.columns([1.6, 1.4])
    with col_sel:
        selected_hub = st.selectbox("Select Indian Agricultural Hub", hub_names, index=default_idx)
    with col_custom:
        use_custom = st.checkbox("Use custom latitude / longitude")
        if use_custom:
            c1, c2 = st.columns(2)
            lat = c1.number_input("Latitude", value=float(INDIAN_AGRI_HUBS[selected_hub]["lat"]), format="%.4f")
            lon = c2.number_input("Longitude", value=float(INDIAN_AGRI_HUBS[selected_hub]["lon"]), format="%.4f")
            zone_label = f"Custom ({lat:.2f}, {lon:.2f})"
        else:
            lat = float(INDIAN_AGRI_HUBS[selected_hub]["lat"])
            lon = float(INDIAN_AGRI_HUBS[selected_hub]["lon"])
            zone_label = INDIAN_AGRI_HUBS[selected_hub]["zone"]

    weather_data, err = cached_weather(lat, lon)

    render_page_header(
        "Weather & Rainfall Forecast",
        f"Live 7-day meteorological and crop evapotranspiration (ET0) outlook for {selected_hub} ({zone_label}).",
        "Open-Meteo Live Feed" if weather_data else "Forecast Unavailable",
        online=bool(weather_data),
    )

    if not weather_data:
        st.error(f"Could not load live forecast from Open-Meteo: {err}")
        return

    cur = weather_data["current"]
    render_stat_grid(
        [
            {"label": "Temperature", "value": f"{cur['temp_c']} C", "delta": cur["condition"]},
            {"label": "Relative Humidity", "value": f"{cur['humidity_pct']}%", "delta": f"Wind {cur['wind_kmh']} km/h"},
            {"label": "7-Day Total Rain", "value": f"{weather_data['total_7d_rain_mm']} mm", "delta": "Cumulative forecast"},
            {"label": "Avg Daily ET0", "value": f"{weather_data['avg_7d_et0_mm']} mm", "delta": "FAO reference crop loss"},
        ]
    )

    df = pd.DataFrame(weather_data["daily"])
    c_chart1, c_chart2 = st.columns([1.4, 1.0])
    with c_chart1:
        st.subheader("Daily Rainfall & Evapotranspiration")
        chart_rain = (
            alt.Chart(df)
            .transform_fold(["rain_mm", "et0_mm"], as_=["Metric", "mm"])
            .mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3)
            .encode(
                x=alt.X("date:T", title="Date", axis=alt.Axis(format="%b %d", labelAngle=0)),
                y=alt.Y("mm:Q", title="Millimeters (mm)"),
                color=alt.Color(
                    "Metric:N",
                    scale=alt.Scale(domain=["rain_mm", "et0_mm"], range=["#2E7D4F", "#A8A296"]),
                    legend=alt.Legend(title=None, orient="top"),
                ),
                xOffset="Metric:N",
                tooltip=["date:T", "Metric:N", "mm:Q"],
            )
            .properties(height=300)
            .configure_view(strokeWidth=0)
        )
        st.altair_chart(chart_rain, width="stretch")

    with c_chart2:
        st.subheader("Temperature Range (Max / Min)")
        temp_chart = (
            alt.Chart(df)
            .transform_fold(["temp_max", "temp_min"], as_=["Series", "Temp C"])
            .mark_line(point=True, strokeWidth=2)
            .encode(
                x=alt.X("date:T", title="Date", axis=alt.Axis(format="%b %d", labelAngle=0)),
                y=alt.Y("Temp C:Q", title="Temperature (C)"),
                color=alt.Color(
                    "Series:N",
                    scale=alt.Scale(domain=["temp_max", "temp_min"], range=["#1B4332", "#7B8C82"]),
                    legend=alt.Legend(title=None, orient="top"),
                ),
                tooltip=["date:T", "Series:N", "Temp C:Q"],
            )
            .properties(height=300)
            .configure_view(strokeWidth=0)
        )
        st.altair_chart(temp_chart, width="stretch")

    high_rain_days = [r["date"] for r in weather_data["daily"] if float(r["rain_mm"] or 0) >= 5.0]
    high_wind_days = [r["date"] for r in weather_data["daily"] if float(r["wind_kmh"] or 0) >= 20.0]
    advisory_notes = []
    if high_rain_days:
        advisory_notes.append(f"Rain >= 5 mm expected on {', '.join(high_rain_days)}: avoid foliar fungicide/pesticide spraying just prior to rain.")
    else:
        advisory_notes.append("No heavy rainfall (>= 5 mm/day) expected in the next 7 days: plan scheduled irrigation based on ET0 demand.")
    if high_wind_days:
        advisory_notes.append(f"Elevated wind speeds (>= 20 km/h) expected on {', '.join(high_wind_days)}: spray during calm early morning hours to limit drift.")

    render_card(
        "Field Operations Summary",
        "<ul style='margin:0; padding-left:18px;'>" + "".join(f"<li>{html.escape(n)}</li>" for n in advisory_notes) + "</ul>",
        icon_name="cloud-rain",
        meta="Derived from Open-Meteo",
        accent=True,
    )

    rows_html = "".join(
        f"<tr><td>{html.escape(r['date'])}</td><td>{html.escape(r['condition'])}</td>"
        f"<td>{r['temp_min']} / {r['temp_max']} C</td><td>{r['rain_mm']} mm ({r['rain_prob']}%)</td>"
        f"<td>{r['et0_mm']} mm</td><td>{r['wind_kmh']} km/h</td></tr>"
        for r in weather_data["daily"]
    )
    st.markdown(
        f"""
<div class="ks-table-wrap" role="region" aria-label="7-day weather forecast table" tabindex="0">
  <table class="ks-table">
    <thead>
      <tr>
        <th scope="col">Date</th><th scope="col">Condition</th><th scope="col">Min / Max</th>
        <th scope="col">Rainfall (Prob)</th><th scope="col">ET0</th><th scope="col">Max Wind</th>
      </tr>
    </thead>
    <tbody>{rows_html}</tbody>
  </table>
</div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# 5. AI Crop Recommendations
# ---------------------------------------------------------------------------
def render_crop_recommendations() -> None:
    profile = get_profile()
    render_page_header(
        "AI Crop Recommendations",
        "Match crops to your soil texture, cropping season, irrigation access, and regional climate using Gemini 2.5 Flash.",
        "Online · Gemini 2.5 Flash",
        online=True,
    )

    with st.form("crop_rec_form"):
        c1, c2, c3 = st.columns(3)
        state = c1.text_input("State / Region", value=profile.get("state", "Haryana"))
        season = c2.selectbox("Cropping Season", ["Rabi (Winter)", "Kharif (Monsoon)", "Zaid (Summer)"])
        soil_type = c3.selectbox("Soil Type", ["Alluvial / Loamy", "Black Cotton (Vertisol)", "Red / Laterite", "Sandy Loam", "Clay Loam"])

        c4, c5, c6 = st.columns(3)
        water = c4.selectbox("Water Availability", ["Irrigated (Canal / Borewell)", "Limited / Drip Irrigation", "Rainfed Only"])
        ph_val = c5.number_input("Soil pH", min_value=4.0, max_value=9.5, value=7.2, step=0.1)
        acres = c6.number_input("Plot Area (acres)", min_value=0.25, max_value=500.0, value=float(profile.get("land_acres", 3.5)), step=0.25)

        goal = st.text_input(
            "Priority or constraints",
            placeholder="e.g. Heat-tolerant varieties, pulse rotation, low water requirement",
        )
        submitted = st.form_submit_button("Generate Crop Plan", type="primary")

    if submitted:
        query_text = f"Recommended crops for {season} in {state} on {soil_type} soil with {water}"
        prompt = f"""
Farm conditions:
- State/Region: {state}
- Season: {season}
- Soil Type: {soil_type}
- Soil pH: {ph_val}
- Water Availability: {water}
- Plot Area: {acres} acres
- Farmer Notes: {goal or 'Balanced yield and market resilience'}

Provide a clear, practical crop recommendation:
1. Top 3 suited crops/varieties for these exact conditions with sowing window and expected crop duration
2. Intercropping or crop-rotation benefit for soil health
3. Key irrigation and pest-watch checkpoints for this season
"""
        with st.spinner("Evaluating crop suitability with Gemini 2.5 Flash..."):
            try:
                plan = ask_gemini(prompt)
                st.subheader("Recommended Crop Options")
                st.write(plan)
                log_query(query_text, "Online (Gemini 2.5 Flash)", "", plan, source="crop_rec")
            except GeminiConnectionError as exc:
                st.error(str(exc))


# ---------------------------------------------------------------------------
# 6. Soil Health Monitoring
# ---------------------------------------------------------------------------
def render_soil_health() -> None:
    render_page_header(
        "Soil Health Monitoring",
        "Evaluate Soil Health Card readings against ICAR thresholds, save field logs locally, and visualize NPK balance.",
        "ICAR Thresholds + SQLite",
        online=True,
    )

    c_form, c_chart = st.columns([1.05, 1.25])
    with c_form:
        with st.form("soil_card_form"):
            plot_name = st.text_input("Plot / Field Name", value="North Plot A")
            crop = st.selectbox("Target Crop", list(CROP_FERTILIZER_STANDARDS.keys()))
            s1, s2 = st.columns(2)
            ph = s1.number_input("Soil pH", min_value=3.5, max_value=10.0, value=7.1, step=0.1)
            oc = s2.number_input("Organic Carbon (%)", min_value=0.05, max_value=3.0, value=0.45, step=0.05)
            s3, s4 = st.columns(2)
            n_val = s3.number_input("Nitrogen (kg/ha)", min_value=20.0, max_value=900.0, value=240.0, step=10.0)
            p_val = s4.number_input("Phosphorus (kg/ha)", min_value=1.0, max_value=120.0, value=14.0, step=1.0)
            s5, s6 = st.columns(2)
            k_val = s5.number_input("Potassium (kg/ha)", min_value=20.0, max_value=700.0, value=195.0, step=10.0)
            ec_val = s6.number_input("EC (dS/m)", min_value=0.05, max_value=8.0, value=0.42, step=0.05)
            notes = st.text_input("Field observation notes", placeholder="Optional notes from lab card")
            save_clicked = st.form_submit_button("Analyze & Save Soil Record", type="primary", width="stretch")

        if save_clicked:
            save_soil_log(plot_name, crop, ph, oc, n_val, p_val, k_val, ec_val, notes)
            st.success(f"Saved soil record for {plot_name}.")

    evaluation = evaluate_soil_metrics(ph, oc, n_val, p_val, k_val, ec_val)

    with c_chart:
        st.subheader("Macronutrient Index vs ICAR Medium Band")
        npk_df = pd.DataFrame(
            [
                {"Nutrient": "Nitrogen (N)", "Measured": n_val, "Benchmark": 280.0, "Pct of Min Optimal": round((n_val / 280.0) * 100, 1)},
                {"Nutrient": "Phosphorus (P)", "Measured": p_val, "Benchmark": 10.0, "Pct of Min Optimal": round((p_val / 10.0) * 100, 1)},
                {"Nutrient": "Potassium (K)", "Measured": k_val, "Benchmark": 108.0, "Pct of Min Optimal": round((k_val / 108.0) * 100, 1)},
                {"Nutrient": "Organic Carbon", "Measured": oc, "Benchmark": 0.50, "Pct of Min Optimal": round((oc / 0.50) * 100, 1)},
            ]
        )
        soil_chart = (
            alt.Chart(npk_df)
            .mark_bar(color="#1B4332", cornerRadiusTopRight=4, cornerRadiusBottomRight=4, height=28)
            .encode(
                y=alt.Y("Nutrient:N", sort=None, title=None),
                x=alt.X("Pct of Min Optimal:Q", title="% of ICAR Minimum Medium Threshold (100% = Adequate)"),
                tooltip=["Nutrient", "Measured", "Benchmark", "Pct of Min Optimal"],
            )
            .properties(height=240)
            .configure_view(strokeWidth=0)
        )
        st.altair_chart(soil_chart, width="stretch")

        rows_html = "".join(
            f"<tr><td>{html.escape(e['parameter'])}</td><td>{html.escape(e['value'])}</td>"
            f"<td><span class='ks-tag {'ks-tag-good' if e['status'] in ('Optimal','High','Normal','Medium') else 'ks-tag-warn'}'>{html.escape(e['status'])}</span></td>"
            f"<td>{html.escape(e['guidance'])}</td></tr>"
            for e in evaluation
        )
        st.markdown(
            f"""
<div class="ks-table-wrap" role="region" aria-label="Soil health assessment" tabindex="0">
  <table class="ks-table">
    <thead><tr><th scope="col">Parameter</th><th scope="col">Reading</th><th scope="col">Status</th><th scope="col">Action</th></tr></thead>
    <tbody>{rows_html}</tbody>
  </table>
</div>
            """,
            unsafe_allow_html=True,
        )

    logs = get_soil_logs(limit=8)
    if logs:
        st.subheader("Saved Soil Health Logs")
        log_rows = "".join(
            f"<tr><td>{html.escape(l['created_at'])}</td><td>{html.escape(l['plot_name'])}</td>"
            f"<td>{html.escape(l['crop'])}</td><td>{l['ph']:.1f}</td><td>{l['organic_carbon']:.2f}%</td>"
            f"<td>{l['nitrogen']:.0f} / {l['phosphorus']:.1f} / {l['potassium']:.0f}</td></tr>"
            for l in logs
        )
        st.markdown(
            f"""
<div class="ks-table-wrap" role="region" aria-label="Saved soil logs" tabindex="0">
  <table class="ks-table">
    <thead><tr><th scope="col">Date</th><th scope="col">Plot</th><th scope="col">Crop</th><th scope="col">pH</th><th scope="col">OC</th><th scope="col">N / P / K (kg/ha)</th></tr></thead>
    <tbody>{log_rows}</tbody>
  </table>
</div>
            """,
            unsafe_allow_html=True,
        )


# ---------------------------------------------------------------------------
# 7. Fertilizer & Farming Recommendations
# ---------------------------------------------------------------------------
def render_fertilizer() -> None:
    profile = get_profile()
    render_page_header(
        "Fertilizer & Farming Schedule",
        "Calculate Urea, DAP, and MOP bag requirements per acre adjusted for soil status, plus stage-wise Gemini AI crop advice.",
        "ICAR Calculator + Gemini AI",
        online=True,
    )

    f1, f2, f3, f4, f5 = st.columns(5)
    crop = f1.selectbox("Crop", list(CROP_FERTILIZER_STANDARDS.keys()), key="fert_crop")
    area = f2.number_input("Area (acres)", min_value=0.25, max_value=500.0, value=float(profile.get("land_acres", 3.5)), step=0.25, key="fert_area")
    n_lvl = f3.selectbox("Soil Nitrogen", ["Low", "Medium", "High"], index=1, key="fert_n")
    p_lvl = f4.selectbox("Soil Phosphorus", ["Low", "Medium", "High"], index=1, key="fert_p")
    k_lvl = f5.selectbox("Soil Potassium", ["Low", "Medium", "High"], index=1, key="fert_k")

    calc = calculate_fertilizer_bags(crop, area, n_lvl, p_lvl, k_lvl)

    render_stat_grid(
        [
            {"label": "Urea Required", "value": f"{calc['urea_kg']} kg", "delta": f"{calc['urea_bags_45kg']} bags (45 kg)"},
            {"label": "DAP Required", "value": f"{calc['dap_kg']} kg", "delta": f"{calc['dap_bags_50kg']} bags (50 kg)"},
            {"label": "MOP Required", "value": f"{calc['mop_kg']} kg", "delta": f"{calc['mop_bags_50kg']} bags (50 kg)"},
            {"label": "Plot Coverage", "value": f"{area:.2f} ac", "delta": f"{crop} · N:{n_lvl} P:{p_lvl} K:{k_lvl}"},
        ]
    )

    st.subheader(f"Stage-Wise Application Schedule ({crop})")
    stage_rows = "".join(
        f"<tr><td><strong>{html.escape(stage)}</strong></td><td>{html.escape(note)}</td></tr>"
        for stage, note in calc["stages"]
    )
    st.markdown(
        f"""
<div class="ks-table-wrap" role="region" aria-label="Stage-wise fertilizer schedule" tabindex="0">
  <table class="ks-table">
    <thead><tr><th scope="col">Growth Stage</th><th scope="col">Recommended Practice</th></tr></thead>
    <tbody>{stage_rows}</tbody>
  </table>
</div>
        """,
        unsafe_allow_html=True,
    )

    st.subheader("Ask AI for Crop Stage Advice")
    stage_q = st.text_input(
        "Specific nutrient or crop management question",
        value=f"Fertilizer schedule for {crop} during flowering stage on {area:.1f} acres",
        key="fert_ai_q",
    )
    if st.button("Get Nutrient Guidance", type="primary", key="fert_ai_btn"):
        with st.spinner("Generating stage-specific fertilizer guidance..."):
            try:
                ans, _ = ask_agronomy_chat(
                    f"Calculated targets for {area} acres of {crop} (Soil N:{n_lvl}, P:{p_lvl}, K:{k_lvl}): "
                    f"Urea {calc['urea_kg']} kg, DAP {calc['dap_kg']} kg, MOP {calc['mop_kg']} kg.\n"
                    f"Farmer question: {stage_q}\n"
                    "Give practical split doses, irrigation timing, and precautions strictly for the requested crop.",
                    active_crop=crop,
                    region_hint=_region_hint(profile),
                )
                st.markdown("**Gemini Stage Advisory**")
                st.write(ans)
                log_query(stage_q, "Online (Gemini 2.5 Flash)", "", ans, source="fertilizer")
            except GeminiConnectionError as exc:
                st.error(str(exc))


# ---------------------------------------------------------------------------
# 8. Crop Disease Identification
# ---------------------------------------------------------------------------
def render_disease_id() -> None:
    profile = get_profile()
    render_page_header(
        "Crop Disease Identification",
        "Upload a clear photograph of affected leaves, stems, or fruit for Gemini 2.5 Flash vision diagnosis, or describe symptoms.",
        "Online · Multimodal Vision AI",
        online=True,
    )

    c_left, c_right = st.columns([1.0, 1.3])
    with c_left:
        crop_name = st.text_input("Crop Name", placeholder="e.g. Brinjal, Tomato, Potato, Mustard")
        symptoms = st.text_area(
            "Describe visible symptoms",
            placeholder="e.g. Wilting shoots, fruit holes, or brown concentric spots on lower leaves",
            height=100,
        )
        uploaded = st.file_uploader(
            "Upload crop or leaf image (JPG, PNG, WebP)",
            type=["jpg", "jpeg", "png", "webp"],
        )
        if uploaded is not None:
            st.image(uploaded, caption="Uploaded field sample", width="stretch")

        analyze_btn = st.button("Diagnose Sample", type="primary", width="stretch")

    with c_right:
        if analyze_btn:
            if uploaded is not None:
                with st.spinner("Inspecting leaf photograph with Gemini 2.5 Flash..."):
                    try:
                        mime = uploaded.type or "image/jpeg"
                        diagnosis = analyze_crop_disease(
                            uploaded.getvalue(), mime, crop_name, symptoms
                        )
                        st.subheader("Visual Diagnosis & Treatment Protocol")
                        st.write(diagnosis)
                        log_query(
                            f"Disease check ({crop_name}): {symptoms}",
                            "Online (Gemini 2.5 Flash)",
                            "",
                            diagnosis,
                            source="disease_vision",
                        )
                    except GeminiConnectionError as exc:
                        st.error(str(exc))
            elif symptoms.strip():
                with st.spinner("Analyzing symptoms with Gemini 2.5 Flash..."):
                    try:
                        diagnosis, _ = ask_agronomy_chat(
                            f"Crop: {crop_name.strip() or 'Not specified'}\n"
                            f"Observed symptoms: {symptoms.strip()}\n"
                            "Provide likely causes, safe treatment steps, and preventive measures. "
                            "If no crop was specified, ask the farmer which crop is affected first.",
                            active_crop=crop_name.strip(),
                            region_hint=_region_hint(profile),
                        )
                        st.subheader("Symptom Diagnosis & Treatment")
                        st.write(diagnosis)
                        log_query(
                            f"Symptom check ({crop_name}): {symptoms}",
                            "Online (Gemini 2.5 Flash)",
                            "",
                            diagnosis,
                            source="disease_text",
                        )
                    except GeminiConnectionError as exc:
                        st.error(str(exc))
            else:
                st.info("Upload a crop image or describe symptoms to generate a treatment protocol.")
        else:
            soil_uri = asset_data_uri("soil-crop-study.webp")
            if soil_uri:
                st.markdown(
                    f"""
<figure class="ks-photo-frame" style="margin:0;">
  <img src="{soil_uri}" alt="Close-up botanical leaf and soil specimen" />
  <figcaption class="ks-photo-caption">Tip: Enter the crop name and photograph the upper and lower leaf surface in daylight for accurate diagnosis</figcaption>
</figure>
                    """,
                    unsafe_allow_html=True,
                )


# ---------------------------------------------------------------------------
# 9. Government Schemes & Farmer Benefits
# ---------------------------------------------------------------------------
def render_schemes() -> None:
    render_page_header(
        "Government Schemes & Benefits",
        "Verified Central agricultural schemes, eligibility summaries, official portals, and live Gemini AI application guidance.",
        "Official Portals + Gemini AI",
        online=True,
    )

    categories = ["All"] + sorted({s["category"] for s in GOV_SCHEMES})
    s1, s2 = st.columns([1.0, 2.0])
    cat_filter = s1.selectbox("Filter by Category", categories)
    text_filter = s2.text_input("Search scheme name or benefit", placeholder="e.g. PM-KISAN, insurance, drip")

    filtered = [
        s for s in GOV_SCHEMES
        if (cat_filter == "All" or s["category"] == cat_filter)
        and (not text_filter.strip() or text_filter.lower() in (s["name"] + s["benefit"] + s["how_to_apply"]).lower())
    ]

    for scheme in filtered:
        body = (
            f"<p style='margin:0 0 8px 0;'><strong>Benefit:</strong> {html.escape(scheme['benefit'])}</p>"
            f"<p style='margin:0 0 8px 0;'><strong>Eligibility:</strong> {html.escape(scheme['eligibility'])}</p>"
            f"<p style='margin:0 0 8px 0;'><strong>How to apply:</strong> {html.escape(scheme['how_to_apply'])}</p>"
            f"<p style='margin:0; font-size:13px;'>Official portal: <a href='{html.escape(scheme['portal'])}' target='_blank' rel='noopener noreferrer'>{html.escape(scheme['portal'])}</a></p>"
        )
        render_card(scheme["name"], body, icon_name="landmark", meta=scheme["category"])

    st.subheader("Ask About Scheme Eligibility or Documents")
    scheme_q = st.text_input("Question about PM-KISAN, PMFBY, KCC, or state subsidies", value="How to apply for PM Kisan scheme?")
    if st.button("Check Scheme Guidance", type="primary", key="scheme_q_btn"):
        with st.spinner("Checking scheme guidance with Gemini AI..."):
            try:
                reply = ask_gemini(
                    "Answer this Indian farmer government-scheme question clearly with required documents, "
                    f"eligibility checks, and official portal steps:\n{scheme_q}"
                )
                st.markdown("**Application Guidance (Gemini AI)**")
                st.write(reply)
                log_query(scheme_q, "Online (Gemini 2.5 Flash)", "", reply, source="schemes")
            except GeminiConnectionError as exc:
                st.error(str(exc))


# ---------------------------------------------------------------------------
# 10. Agricultural Market Prices
# ---------------------------------------------------------------------------
def render_market_prices() -> None:
    render_page_header(
        "Agricultural Market Prices",
        "Official Government of India Minimum Support Prices (MSP) and optional live daily APMC mandi arrivals via data.gov.in Agmarknet.",
        "GoI MSP + Optional Agmarknet",
        online=True,
    )

    tab_msp, tab_live = st.tabs(["GoI Minimum Support Price (MSP)", "Live APMC Mandi Feed (data.gov.in)"])

    with tab_msp:
        df_msp = pd.DataFrame(MSP_REFERENCE)
        season_pick = st.selectbox("Season", ["All", "Rabi 2025-26", "Kharif 2024-25"])
        if season_pick != "All":
            df_msp = df_msp[df_msp["season"] == season_pick]

        msp_chart = (
            alt.Chart(df_msp)
            .mark_bar(color="#1B4332", cornerRadiusTopRight=4, cornerRadiusBottomRight=4)
            .encode(
                y=alt.Y("commodity:N", sort="-x", title=None),
                x=alt.X("msp_rs_qtl:Q", title="MSP (Rs per Quintal)"),
                tooltip=["commodity", "season", "msp_rs_qtl", "source"],
            )
            .properties(height=320)
            .configure_view(strokeWidth=0)
        )
        st.altair_chart(msp_chart, width="stretch")

        rows_html = "".join(
            f"<tr><td>{html.escape(r['commodity'])}</td><td>{html.escape(r['season'])}</td>"
            f"<td>Rs {r['msp_rs_qtl']:,}</td><td>{html.escape(r['source'])}</td></tr>"
            for _, r in df_msp.iterrows()
        )
        st.markdown(
            f"""
<div class="ks-table-wrap" role="region" aria-label="Government of India MSP reference rates" tabindex="0">
  <table class="ks-table">
    <thead><tr><th scope="col">Commodity</th><th scope="col">Marketing Season</th><th scope="col">MSP (per Quintal)</th><th scope="col">Source</th></tr></thead>
    <tbody>{rows_html}</tbody>
  </table>
</div>
            """,
            unsafe_allow_html=True,
        )

    with tab_live:
        st.markdown(
            "<div class='ks-card'><p style='margin:0;'>To fetch live daily APMC mandi arrivals and modal prices without using dummy data, provide a free public <strong>data.gov.in</strong> Agmarknet API key below.</p></div>",
            unsafe_allow_html=True,
        )
        c1, c2, c3 = st.columns([1.4, 1.0, 1.0])
        ag_key = c1.text_input("data.gov.in API Key", type="password", key="agmarknet_key")
        ag_state = c2.text_input("State filter (optional)", placeholder="e.g. Haryana, Punjab")
        ag_comm = c3.text_input("Commodity filter (optional)", placeholder="e.g. Wheat, Mustard")

        if st.button("Fetch Live Mandi Rates", type="primary"):
            records, err = fetch_agmarknet_prices(ag_key, ag_state, ag_comm, limit=25)
            if err:
                st.warning(err)
            elif not records:
                st.info("No matching mandi records returned for those filters today.")
            else:
                live_df = pd.DataFrame(records)
                st.dataframe(live_df, width="stretch")


# ---------------------------------------------------------------------------
# 11. Contact, Support & Help
# ---------------------------------------------------------------------------
def render_support() -> None:
    render_page_header(
        "Contact, Support & Help",
        "Official farmer helplines, online AI guidance documentation, and local support ticket logging.",
        "Support Desk",
        online=True,
    )

    c_left, c_right = st.columns([1.1, 1.0])
    with c_left:
        st.subheader("Submit a Support Request")
        with st.form("support_form"):
            s_name = st.text_input("Your Name")
            s_contact = st.text_input("Phone or Village / District")
            s_cat = st.selectbox("Topic", ["AI Chat & Crop Accuracy", "Voice / Microphone Issue", "Weather & Soil Logs", "Scheme / Mandi Data", "Other"])
            s_msg = st.text_area("Describe your question or issue", height=110)
            submit_ticket = st.form_submit_button("Submit Support Ticket", type="primary")

        if submit_ticket:
            if not s_name.strip() or not s_msg.strip():
                st.warning("Please provide your name and message.")
            else:
                save_support_ticket(s_name, s_contact, s_cat, s_msg)
                st.success("Support ticket saved locally.")

        tickets = get_support_tickets(limit=5)
        if tickets:
            st.subheader("Recent Tickets")
            t_rows = "".join(
                f"<tr><td>{html.escape(t['created_at'])}</td><td>{html.escape(t['category'])}</td>"
                f"<td>{html.escape(t['message'][:70])}</td><td><span class='ks-tag ks-tag-good'>{html.escape(t['status'])}</span></td></tr>"
                for t in tickets
            )
            st.markdown(
                f"""
<div class="ks-table-wrap" role="region" aria-label="Submitted support tickets" tabindex="0">
  <table class="ks-table">
    <thead><tr><th scope="col">Date</th><th scope="col">Topic</th><th scope="col">Message</th><th scope="col">Status</th></tr></thead>
    <tbody>{t_rows}</tbody>
  </table>
</div>
                """,
                unsafe_allow_html=True,
            )

    with c_right:
        render_card(
            "National Farmer Helplines",
            (
                "<ul style='margin:0; padding-left:18px;'>"
                "<li><strong>Kisan Call Centre (KCC):</strong> <span class='ks-num'>1800-180-1551</span> (Toll-free, 6:00 AM to 10:00 PM)</li>"
                "<li><strong>PM-KISAN Helpline:</strong> <span class='ks-num'>155261</span> / <span class='ks-num'>011-24300606</span></li>"
                "<li><strong>Crop Insurance (PMFBY):</strong> <span class='ks-num'>14447</span></li>"
                "</ul>"
            ),
            icon_name="phone",
            meta="Official GoI Numbers",
            accent=True,
        )

        with st.expander("How KrishiSahay Online AI works"):
            st.write(
                "All questions are processed dynamically by Gemini 2.5 Flash using strict crop-specific isolation "
                "and conversation context so advice for Brinjal, Tomato, Wheat, or any other crop stays accurate."
            )
        with st.expander("API Key & Connection Errors"):
            st.write(
                "KrishiSahay reads GEMINI_API_KEY from server environment variables or the project .env file. "
                "If internet access is unavailable or the key is invalid, a clear connection error is displayed."
            )
        with st.expander("Using Voice Input and Audio Playback"):
            st.write(
                "Allow microphone access in your browser, record your question, and press Get Spoken Answer. "
                "You can also run the dedicated voice interface via `streamlit run voice.py`."
            )

