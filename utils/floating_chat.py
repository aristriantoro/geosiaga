"""Global Floating GeoSiaga AI Chatbot Widget (available on all pages)."""

import html
import os
import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from utils.chatbot import answer_question
from utils.helpers import format_int


def render_floating_chatbot(df: pd.DataFrame) -> None:
    """Render the floating circular AI button and popup chat window across all pages."""
    load_dotenv(override=True)
    ml_eval = st.session_state.get("ml_eval")

    if "chat_open" not in st.session_state:
        st.session_state["chat_open"] = False
    if "chat_minimized" not in st.session_state:
        st.session_state["chat_minimized"] = False
    if "chat_history" not in st.session_state:
        st.session_state["chat_history"] = [
            {
                "role": "assistant",
                "content": (
                    "Halo! Saya **GeoSiaga AI**. Tanyakan statistik bencana Sumatra "
                    "(2020–2026), tren tahunan, atau performa model **Decision Tree, "
                    "Random Forest, dan Naive Bayes**."
                ),
                "mode": "System",
            }
        ]

    # Floating circular launcher button (bottom-right)
    with st.container(key="floating_chat_launcher"):
        btn_icon = "✕" if (st.session_state["chat_open"] and not st.session_state["chat_minimized"]) else "🤖"
        if st.button(
            btn_icon,
            key="floating_chat_toggle_btn",
            help="Tanya GeoSiaga AI",
        ):
            if st.session_state["chat_open"] and not st.session_state["chat_minimized"]:
                st.session_state["chat_open"] = False
            else:
                st.session_state["chat_open"] = True
                st.session_state["chat_minimized"] = False
            st.rerun()

    # Minimized bar (optional compact pill above button)
    if st.session_state["chat_open"] and st.session_state["chat_minimized"]:
        with st.container(key="floating_chat_minimized"):
            c_lbl, c_rest, c_cls = st.columns([3.5, 0.8, 0.8])
            with c_lbl:
                st.markdown(
                    '<div style="color:#FFFFFF;font-weight:700;font-size:0.82rem;padding-top:0.35rem;">'
                    "🤖 GeoSiaga AI <span style='color:#10B981;font-size:0.72rem;'>● Online</span>"
                    "</div>",
                    unsafe_allow_html=True,
                )
            with c_rest:
                if st.button("▢", key="chat_restore_btn", help="Buka kembali"):
                    st.session_state["chat_minimized"] = False
                    st.rerun()
            with c_cls:
                if st.button("✕", key="chat_close_min_btn", help="Tutup"):
                    st.session_state["chat_open"] = False
                    st.session_state["chat_minimized"] = False
                    st.rerun()
        return

    if not st.session_state["chat_open"]:
        return

    groq_ok = bool(os.getenv("GROQ_API_KEY", "").strip())
    gemini_ok = bool(os.getenv("GEMINI_API_KEY", "").strip())
    engine_label = "Groq AI" if groq_ok else ("Gemini AI" if gemini_ok else "Dataset Engine")

    # Floating Popup Chat Window
    with st.container(key="floating_chat_popup"):
        # Navy Header with AI icon, status, minimize & close
        with st.container(key="floating_chat_header"):
            h_info, h_min, h_close = st.columns([4.4, 0.8, 0.8])
            with h_info:
                st.html(
                    f"""
                    <div class="fchat-header-brand">
                        <div class="fchat-header-icon">🤖</div>
                        <div>
                            <div class="fchat-header-title">GeoSiaga AI</div>
                            <div class="fchat-header-status">
                                <span class="fchat-online-dot"></span> Online &bull; {engine_label} &bull; {format_int(len(df))} data
                            </div>
                        </div>
                    </div>
                    """
                )
            with h_min:
                if st.button("—", key="fchat_min_btn", help="Minimize"):
                    st.session_state["chat_minimized"] = True
                    st.rerun()
            with h_close:
                if st.button("✕", key="fchat_close_btn", help="Tutup"):
                    st.session_state["chat_open"] = False
                    st.session_state["chat_minimized"] = False
                    st.rerun()

        # Scrollable Chat Messages Area
        with st.container(height=280, border=False, key="floating_chat_messages"):
            for msg in st.session_state["chat_history"]:
                if msg["role"] == "user":
                    safe_txt = html.escape(msg["content"]).replace("\n", "<br>")
                    st.markdown(
                        f'<div class="fchat-row-user"><div class="fchat-bubble-user">{safe_txt}</div></div>',
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(
                        f'<div class="fchat-row-ai">'
                        f'<div class="fchat-avatar">AI</div>'
                        f'<div class="fchat-bubble-ai">{msg["content"]}</div>'
                        f"</div>",
                        unsafe_allow_html=True,
                    )
                    if msg.get("mode") and msg["mode"] != "System":
                        st.caption(f"Sumber: {msg['mode']}")

        # Quick Questions
        quick_questions = [
            "Bencana dominan?",
            "Tren 2024?",
            "Provinsi terawan?",
            "Performa 3 model?",
        ]
        quick_map = {
            "Bencana dominan?": "Apa bencana paling dominan di Sumatra?",
            "Tren 2024?": "Bagaimana tren bencana tahun 2024?",
            "Provinsi terawan?": "Provinsi mana yang paling rawan berdasarkan jumlah kejadian?",
            "Performa 3 model?": "Bagaimana performa ketiga algoritma?",
        }
        q_cols = st.columns(2)
        picked_quick = None
        for idx, short_lbl in enumerate(quick_questions):
            with q_cols[idx % 2]:
                if st.button(short_lbl, key=f"fchat_q_{idx}", use_container_width=True):
                    picked_quick = quick_map[short_lbl]

        # Bottom Input Form with Orange Send Button
        with st.form(key="floating_chat_form", clear_on_submit=True):
            in_c, send_c = st.columns([4.2, 1.3])
            with in_c:
                user_msg = st.text_input(
                    "Pesan",
                    placeholder="Tanya data atau mitigasi bencana...",
                    label_visibility="collapsed",
                )
            with send_c:
                sent = st.form_submit_button("Kirim", use_container_width=True)

        pending_q = picked_quick or (user_msg.strip() if sent and user_msg.strip() else None)
        if pending_q:
            st.session_state["chat_history"].append({"role": "user", "content": pending_q})
            with st.spinner("GeoSiaga AI sedang memproses..."):
                reply, mode_used = answer_question(pending_q, df, ml_eval)
            st.session_state["chat_history"].append(
                {"role": "assistant", "content": reply, "mode": mode_used}
            )
            st.rerun()
