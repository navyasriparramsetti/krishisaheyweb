"""Standalone Online Voice Assistant entry point for KrishiSahay (Gemini 2.5 Flash)."""

from __future__ import annotations

import streamlit as st
from streamlit_mic_recorder import mic_recorder

from services.database import get_profile, init_db, log_query
from services.gemini_client import GeminiConnectionError, ask_agronomy_chat, resolve_api_key
from services.voice_io import speak_text, speech_to_text
from ui.theme import inject_theme_css, render_brand_sidebar, render_card, render_page_header


def main() -> None:
    st.set_page_config(
        page_title="KrishiSahay | Voice Agricultural Assistant",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    init_db()
    inject_theme_css()

    if "standalone_voice_messages" not in st.session_state:
        st.session_state["standalone_voice_messages"] = []
    if "standalone_voice_crop" not in st.session_state:
        st.session_state["standalone_voice_crop"] = ""

    profile = get_profile()
    region_hint = ", ".join(p for p in (profile.get("district", ""), profile.get("state", "")) if p)
    api_ready = bool(resolve_api_key())

    with st.sidebar:
        render_brand_sidebar("Voice Advisory")
        st.markdown(
            "<p style='font-size:13px; color:#3D5245; margin-bottom:12px;'>"
            "Online voice assistant powered by SpeechRecognition, gTTS, and Gemini 2.5 Flash with crop-isolated conversation memory."
            "</p>",
            unsafe_allow_html=True,
        )
        st.caption(f"Gemini 2.5 Flash: {'Connected (env)' if api_ready else 'Missing GEMINI_API_KEY'}")
        if st.button("Reset Voice Conversation", width="stretch"):
            st.session_state["standalone_voice_messages"] = []
            st.session_state["standalone_voice_crop"] = ""
            st.session_state["standalone_voice_query"] = ""
            st.rerun()

    render_page_header(
        "Voice Agricultural Assistant",
        "Speak or type your crop question to get live Gemini 2.5 Flash advice with spoken audio playback.",
        "Online · Voice + Gemini AI" if api_ready else "Missing GEMINI_API_KEY",
        online=api_ready,
    )

    col_rec, col_out = st.columns([1.05, 1.35])

    with col_rec:
        render_card(
            "Speak Your Question",
            "<p style='margin:0; font-size:14px;'>Press Start Recording, name your crop and ask your question clearly, then press Stop Recording.</p>",
            icon_name="mic",
            meta=f"Crop focus: {st.session_state['standalone_voice_crop'] or 'Auto-detect'}",
            accent=True,
        )

        audio = mic_recorder(
            start_prompt="Start Recording",
            stop_prompt="Stop Recording",
            key="recorder",
        )

        if audio and audio.get("bytes"):
            st.audio(audio["bytes"])
            spoken_text, err = speech_to_text(audio["bytes"])
            if spoken_text:
                st.session_state["standalone_voice_query"] = spoken_text
                st.success(f"Recognized: {spoken_text}")
            elif err:
                st.error(err)

        user_query = st.text_area(
            "Or type your question",
            value=st.session_state.get("standalone_voice_query", ""),
            placeholder="e.g. What pests affect Tomato and how should I manage them?",
            height=110,
            key="standalone_voice_textarea",
        )

        ask_clicked = st.button("Get Answer", type="primary", width="stretch")

    with col_out:
        if ask_clicked:
            if not user_query.strip():
                st.warning("Please enter or speak your question.")
            else:
                with st.spinner("Generating crop-specific AI response..."):
                    try:
                        ai_answer, updated_crop = ask_agronomy_chat(
                            user_query,
                            history=st.session_state["standalone_voice_messages"],
                            active_crop=st.session_state["standalone_voice_crop"],
                            region_hint=region_hint,
                        )
                        st.session_state["standalone_voice_crop"] = updated_crop
                        st.session_state["standalone_voice_messages"].append(
                            {"role": "user", "content": user_query.strip()}
                        )
                        st.session_state["standalone_voice_messages"].append(
                            {"role": "assistant", "content": ai_answer}
                        )
                        log_query(user_query, "Online (Gemini 2.5 Flash)", "", ai_answer, source="voice_standalone")

                        if updated_crop:
                            st.caption(f"Active crop context: {updated_crop}")
                        st.subheader("AI Answer")
                        st.write(ai_answer)

                        try:
                            audio_file = speak_text(ai_answer)
                            st.subheader("Spoken Playback")
                            st.audio(audio_file)
                        except Exception as exc:
                            st.warning(f"Speech synthesis unavailable: {exc}")
                    except GeminiConnectionError as exc:
                        st.error(str(exc))
        elif st.session_state["standalone_voice_messages"]:
            st.subheader("Conversation History")
            for msg in st.session_state["standalone_voice_messages"]:
                with st.chat_message(msg["role"]):
                    st.write(msg["content"])
        else:
            render_card(
                "Example Questions by Crop",
                (
                    "<ul style='margin:0; padding-left:18px;'>"
                    "<li>How do I control shoot and fruit borer in Brinjal?</li>"
                    "<li>What causes leaf curl in Tomato and how do I prevent it?</li>"
                    "<li>Which fertilizer schedule works best for Wheat at crown root stage?</li>"
                    "<li>How do I protect Potato from late blight in humid weather?</li>"
                    "</ul>"
                ),
                icon_name="sprout",
                meta="Dynamic Gemini AI",
            )


if __name__ == "__main__":
    main()
