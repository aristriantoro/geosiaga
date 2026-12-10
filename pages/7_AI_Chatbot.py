"""Page 7: GeoSiaga AI Assistant Chatbot."""

import os
import html
import streamlit as st
from dotenv import load_dotenv

from utils.chatbot import answer_question
from utils.data_loader import get_dataset, get_period_string
from utils.helpers import format_int, render_page_header

load_dotenv(override=True)
df = get_dataset()
period_str = get_period_string(df)
ml_eval = st.session_state.get("ml_eval")

groq_configured = bool(os.getenv("GROQ_API_KEY", "").strip())
gemini_configured = bool(os.getenv("GEMINI_API_KEY", "").strip())

if groq_configured:
    engine_badge = "Groq API + Konteks Dataset Aktual"
elif gemini_configured:
    engine_badge = "Gemini API + Konteks Dataset Aktual"
else:
    engine_badge = "Dataset Rule-Based Engine (Lokal)"

render_page_header(
    title="GeoSiaga AI Mitigasi Assistant",
    subtitle="Asisten cerdas untuk menanyakan statistik, pola bencana Sumatra, dan hasil evaluasi model Machine Learning.",
    badge=engine_badge,
    secondary_badge=f"Periode Data: {period_str}",
)

st.markdown(
    f"""
    <div class="chatbot-topbar">
        <div style="display:flex;align-items:center;gap:0.75rem;">
            <div style="width:38px;height:38px;border-radius:10px;background:#F59E0B;color:#060F1E !important;display:flex;align-items:center;justify-content:center;font-weight:800;font-family:'JetBrains Mono',monospace;">AI</div>
            <div>
                <div style="font-weight:800;font-size:0.98rem;">GeoSiaga AI Assistant</div>
                <div style="font-size:0.75rem;color:#CBD5E1 !important;">Tanyakan pola bencana Sumatra, perbandingan model AI, atau statistik dampak</div>
            </div>
        </div>
        <span class="chatbot-status-pill">&bull; Terhubung ke {format_int(len(df))} Kejadian</span>
    </div>
    """,
    unsafe_allow_html=True,
)

if "chat_history" not in st.session_state:
    st.session_state["chat_history"] = [
        {
            "role": "assistant",
            "content": (
                "Halo! Saya **GeoSiaga AI**. Saya siap membantu menganalisis data bencana alam "
                "di Sumatra (2020–2026), statistik korban, tren tahunan, serta perbandingan algoritma "
                "**Decision Tree, Random Forest, dan Naive Bayes**. Silakan ajukan pertanyaan Anda!"
            ),
            "mode": "System",
        }
    ]

# Quick Prompt Pills
st.markdown("**Pertanyaan Cepat:**")
suggestions = [
    "Apa bencana paling dominan di Sumatra?",
    "Bagaimana tren bencana tahun 2024?",
    "Provinsi mana yang paling rawan berdasarkan jumlah kejadian?",
    "Bagaimana performa ketiga algoritma?",
    "Jenis bencana apa yang paling sering terjadi di Lampung?",
    "Apa perbedaan Decision Tree dan Random Forest?",
]

s_cols = st.columns(3)
selected_suggestion = None
for idx, q_text in enumerate(suggestions):
    with s_cols[idx % 3]:
        if st.button(q_text, key=f"sug_{idx}", use_container_width=True):
            selected_suggestion = q_text

st.markdown("---")

# Render Chat History
for msg in st.session_state["chat_history"]:
    if msg["role"] == "user":
        safe_txt = html.escape(msg["content"]).replace("\n", "<br>")
        st.markdown(
            f'<div class="chat-row-user"><div class="chat-bubble-user">{safe_txt}</div></div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"""
            <div class="chat-row-ai">
                <div class="chat-avatar-ai">AI</div>
                <div class="chat-bubble-ai">{msg["content"]}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if msg.get("mode") and msg["mode"] != "System":
            st.caption(f"Sumber jawaban: {msg['mode']}")

# Input Form
with st.form(key="chat_form", clear_on_submit=True):
    in_col, btn_col = st.columns([5, 1])
    with in_col:
        user_input = st.text_input(
            "Tulis pertanyaan Anda",
            placeholder="Ketik pertanyaan seputar data & mitigasi bencana Sumatra...",
            label_visibility="collapsed",
        )
    with btn_col:
        send_clicked = st.form_submit_button("Kirim", type="primary", use_container_width=True)

active_question = selected_suggestion or (user_input.strip() if send_clicked and user_input.strip() else None)

if active_question:
    st.session_state["chat_history"].append({"role": "user", "content": active_question})
    with st.spinner("Menganalisis dataset dan menyusun jawaban..."):
        reply, mode_used = answer_question(active_question, df, ml_eval)
    st.session_state["chat_history"].append(
        {"role": "assistant", "content": reply, "mode": mode_used}
    )
    st.rerun()

if st.button("Bersihkan Riwayat Percakapan", type="secondary"):
    st.session_state["chat_history"] = st.session_state["chat_history"][:1]
    st.rerun()
