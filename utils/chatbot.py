"""GeoSiaga AI Assistant: Gemini API integration with Pandas rule-based fallback."""

import os
import re
from typing import Any
import pandas as pd
import requests
from dotenv import load_dotenv

import config
from utils.eda import compute_kpis, generate_disaster_insights
from utils.helpers import format_int

load_dotenv(override=True)


def build_dataset_context(df: pd.DataFrame, ml_eval: dict[str, Any] | None = None) -> str:
    """Build a strictly factual statistical context from the active dataset & ML results."""
    kpis = compute_kpis(df)
    type_counts = df[config.TARGET_COL].value_counts().to_dict()
    prov_counts = df["Provinsi"].value_counts().to_dict()
    year_counts = df["Tahun"].value_counts().sort_index().to_dict()

    lines = [
        f"Total kejadian: {kpis['total_events']}",
        f"Jumlah kategori bencana: {kpis['total_types']}",
        f"Jumlah provinsi: {kpis['total_provinces']}",
        f"Total meninggal: {kpis['total_deaths']}",
        f"Total hilang: {kpis['total_missing']}",
        f"Total luka/sakit: {kpis['total_injured']}",
        f"Total menderita/mengungsi: {kpis['total_displaced']}",
        f"Distribusi jenis bencana: {type_counts}",
        f"Distribusi provinsi: {prov_counts}",
        f"Tren per tahun: {year_counts}",
    ]

    if ml_eval and "comparison_df" in ml_eval:
        comp_records = ml_eval["comparison_df"].to_dict(orient="records")
        lines.append(f"Hasil evaluasi model ML aktual: {comp_records}")
    else:
        lines.append("Model ML belum dilatih pada sesi ini.")

    return "\n".join(lines)


def _build_system_instruction(context: str) -> str:
    """Build strict dataset-grounded system instruction for LLM providers."""
    return (
        "Anda adalah GeoSiaga AI Assistant, asisten analisis data kebencanaan Sumatra. "
        "Jawab pertanyaan pengguna secara jelas, ringkas, dan profesional dalam Bahasa Indonesia. "
        "ATURAN KETAT: Gunakan HANYA angka dan fakta dari konteks dataset dan hasil evaluasi ML berikut. "
        "Jangan pernah mengarang angka, statistik, atau akurasi model yang tidak ada di konteks. "
        "Jika informasi tidak tersedia di konteks, nyatakan dengan jujur.\n\n"
        f"KONTEKS DATA AKTUAL:\n{context}"
    )


def _call_groq_api(question: str, context: str) -> tuple[str | None, str | None]:
    """
    Call Groq OpenAI-compatible Chat Completions API using GROQ_API_KEY.

    Returns (reply_text, error_reason).
    """
    load_dotenv(override=True)
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key:
        return None, None

    configured_model = os.getenv("GROQ_MODEL", "qwen/qwen3.8-27b").strip() or "qwen/qwen3.8-27b"
    candidate_models = list(
        dict.fromkeys([configured_model, "qwen/qwen3.8-27b", "openai/gpt-oss-120b", "openai/gpt-oss-20b"])
    )
    url = "https://api.groq.com/openai/v1/chat/completions"

    last_err = None
    for model in candidate_models:
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": _build_system_instruction(context)},
                {"role": "user", "content": question},
            ],
            "temperature": 0.2,
            "max_tokens": 900,
        }

        try:
            resp = requests.post(
                url,
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json=payload,
                timeout=20,
            )
            if resp.status_code == 200:
                data = resp.json()
                choices = data.get("choices", [])
                if choices:
                    content = choices[0].get("message", {}).get("content", "")
                    if content:
                        return content.strip(), None
                last_err = f"Respons Groq ({model}) kosong."
                continue
            try:
                err_msg = resp.json().get("error", {}).get("message", resp.text[:180])
            except Exception:
                err_msg = resp.text[:180]
            last_err = f"HTTP {resp.status_code}: {err_msg}"
            # Retry next model only if model does not exist / inaccessible
            if resp.status_code in (400, 404):
                continue
            return None, last_err
        except Exception as exc:
            return None, f"Koneksi gagal: {exc}"

    return None, last_err


def _call_gemini_api(question: str, context: str) -> tuple[str | None, str | None]:
    """
    Call Google Gemini REST API using GEMINI_API_KEY from environment variables.

    Returns (reply_text, error_reason).
    """
    load_dotenv(override=True)
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None, None

    model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash").strip() or "gemini-2.0-flash"
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

    system_instruction = _build_system_instruction(context)

    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [{"text": f"{system_instruction}\n\nPertanyaan pengguna: {question}"}],
            }
        ],
        "generationConfig": {"temperature": 0.2, "maxOutputTokens": 700},
    }

    try:
        resp = requests.post(url, params={"key": api_key}, json=payload, timeout=20)
        if resp.status_code == 200:
            data = resp.json()
            candidates = data.get("candidates", [])
            if candidates:
                parts = candidates[0].get("content", {}).get("parts", [])
                if parts and "text" in parts[0]:
                    return parts[0]["text"].strip(), None
            return None, "Respons Gemini kosong."
        try:
            err_msg = resp.json().get("error", {}).get("message", resp.text[:180])
        except Exception:
            err_msg = resp.text[:180]
        return None, f"HTTP {resp.status_code}: {err_msg}"
    except Exception as exc:
        return None, f"Koneksi gagal: {exc}"


def _answer_rule_based(
    question: str,
    df: pd.DataFrame,
    ml_eval: dict[str, Any] | None = None,
) -> str:
    """Deterministic Pandas-backed fallback responder."""
    q = question.lower().strip()
    kpis = compute_kpis(df)

    # Check if user asks about a specific province
    matched_prov = next((p for p in config.SUMATRA_PROVINCES if p.lower() in q), None)
    if matched_prov:
        sub = df[df["Provinsi"] == matched_prov]
        if sub.empty:
            return f"Tidak terdapat data kejadian untuk provinsi **{matched_prov}**."
        top_types = sub[config.TARGET_COL].value_counts()
        top_name = top_types.index[0]
        top_n = int(top_types.iloc[0])
        deaths = int(sub["Meninggal"].sum())
        displaced = int(sub["menderita_mengungsi"].sum())
        breakdown = "\n".join(
            f"- **{k}**: {format_int(v)} kejadian" for k, v in top_types.head(5).items()
        )
        return (
            f"Di **{matched_prov}**, tercatat total **{format_int(len(sub))}** kejadian bencana.\n\n"
            f"Jenis bencana yang paling sering terjadi adalah **{top_name}** "
            f"(**{format_int(top_n)}** kejadian), dengan total **{format_int(deaths)}** korban meninggal "
            f"dan **{format_int(displaced)}** jiwa menderita/mengungsi.\n\n"
            f"**5 Jenis Bencana Terbanyak di {matched_prov}:**\n{breakdown}"
        )

    # Check if user asks about a specific year (2020-2026)
    year_match = re.search(r"\b(202[0-6])\b", q)
    if year_match and ("tren" in q or "tahun" in q or "kejadian" in q or "bencana" in q):
        yr = int(year_match.group(1))
        sub = df[df["Tahun"] == yr]
        if sub.empty:
            return f"Tidak ada data kejadian pada tahun **{yr}**."
        top_type = sub[config.TARGET_COL].value_counts()
        top_prov = sub["Provinsi"].value_counts()
        return (
            f"Pada tahun **{yr}**, tercatat **{format_int(len(sub))}** kejadian bencana di Sumatra.\n"
            f"- **Jenis bencana terbanyak:** {top_type.index[0]} ({format_int(top_type.iloc[0])} kejadian)\n"
            f"- **Provinsi terbanyak:** {top_prov.index[0]} ({format_int(top_prov.iloc[0])} kejadian)\n"
            f"- **Korban meninggal:** {format_int(sub['Meninggal'].sum())} jiwa\n"
            f"- **Menderita/mengungsi:** {format_int(sub['menderita_mengungsi'].sum())} jiwa"
        )

    # ML Conceptual & Performance Questions
    if "decision tree" in q and "random forest" in q:
        return (
            "**Perbedaan Decision Tree dan Random Forest:**\n"
            "- **Decision Tree** membangun satu pohon keputusan tunggal berdasarkan pemisahan fitur terbaik "
            "(misalnya Gini impurity atau entropy). Model ini mudah diinterpretasikan, tetapi cenderung lebih rentan "
            "terhadap *overfitting* pada data yang kompleks.\n"
            "- **Random Forest** merupakan metode *ensemble* (bagging) yang menggabungkan banyak Decision Tree "
            "yang dilatih pada subset data dan subset fitur acak, lalu mengambil keputusan melalui *majority voting*. "
            "Hasilnya umumnya lebih stabil dan memiliki generalisasi lebih baik dibanding satu pohon tunggal."
        )

    if "naive bayes" in q:
        return (
            "**Kelebihan Algoritma Naive Bayes (Gaussian Naive Bayes):**\n"
            "- Proses pelatihan dan prediksi sangat cepat serta efisien secara komputasi.\n"
            "- Bekerja baik pada dataset berdimensi tinggi dan membutuhkan parameter yang relatif sedikit.\n"
            "- Menghasilkan estimasi probabilitas kelas secara langsung berdasarkan Teorema Bayes.\n"
            "- Cocok sebagai *baseline* model probabilistik untuk membandingkan performa dengan model berbasis pohon."
        )

    if "confusion matrix" in q:
        return (
            "**Cara Membaca Confusion Matrix:**\n"
            "Confusion matrix membandingkan kelas **aktual** (baris) dengan kelas **prediksi model** (kolom):\n"
            "- **True Positive (TP):** Sampel kelas tertentu yang diprediksi benar sebagai kelas tersebut (nilai pada diagonal utama).\n"
            "- **False Positive (FP):** Sampel kelas lain yang keliru diprediksi sebagai kelas target (jumlah kolom kelas target di luar diagonal).\n"
            "- **False Negative (FN):** Sampel kelas target yang keliru diprediksi sebagai kelas lain (jumlah baris kelas target di luar diagonal).\n"
            "- **True Negative (TN):** Sampel bukan kelas target yang juga diprediksi bukan kelas target."
        )

    if any(k in q for k in ("accuracy", "akurasi", "performa", "terbaik", "algoritma mana")):
        if not ml_eval or "comparison_df" not in ml_eval:
            return (
                "Model Machine Learning belum dilatih pada sesi ini. Silakan buka halaman "
                "**Machine Learning**, pilih skenario eksperimen, lalu klik **Latih Ketiga Model** "
                "untuk melihat hasil evaluasi aktual."
            )
        comp_df: pd.DataFrame = ml_eval["comparison_df"]
        best_row = comp_df.sort_values("Accuracy", ascending=False).iloc[0]
        table_lines = "\n".join(
            f"- **{r['Algoritma']}**: Accuracy {r['Accuracy']:.2f}%, "
            f"Precision (Weighted) {r['Precision (Weighted)']:.2f}%, "
            f"Recall (Weighted) {r['Recall (Weighted)']:.2f}%, "
            f"F1-Score (Weighted) {r['F1-Score (Weighted)']:.2f}%"
            for _, r in comp_df.iterrows()
        )
        return (
            f"Berdasarkan hasil evaluasi aktual pada data uji, algoritma dengan **Accuracy tertinggi** adalah "
            f"**{best_row['Algoritma']}** sebesar **{best_row['Accuracy']:.2f}%**.\n\n"
            f"**Ringkasan Performa Ketiga Model:**\n{table_lines}"
        )

    # Dataset Statistics Questions
    if "total" in q and ("kejadian" in q or "bencana" in q or "data" in q):
        return (
            f"Total kejadian bencana alam yang tercatat di wilayah Sumatra pada dataset adalah "
            f"**{format_int(kpis['total_events'])}** kejadian, mencakup **{kpis['total_types']}** jenis bencana "
            f"di **{kpis['total_provinces']}** provinsi."
        )

    if any(k in q for k in ("paling banyak", "dominan", "sering terjadi", "jenis bencana")):
        counts = df[config.TARGET_COL].value_counts()
        lines = "\n".join(
            f"- **{k}**: {format_int(v)} kejadian ({v / len(df) * 100:.1f}%)"
            for k, v in counts.items()
        )
        return (
            f"Jenis bencana yang paling banyak terjadi di Sumatra adalah **{counts.index[0]}** "
            f"dengan **{format_int(counts.iloc[0])}** kejadian.\n\n"
            f"**Distribusi Lengkap Jenis Bencana:**\n{lines}"
        )

    if "provinsi" in q and any(k in q for k in ("tertinggi", "terbanyak", "rawan", "distribusi")):
        prov_counts = df["Provinsi"].value_counts()
        lines = "\n".join(
            f"- **{k}**: {format_int(v)} kejadian" for k, v in prov_counts.items()
        )
        return (
            f"Provinsi dengan jumlah kejadian bencana tertinggi adalah **{prov_counts.index[0]}** "
            f"sebanyak **{format_int(prov_counts.iloc[0])}** kejadian.\n\n"
            f"**Distribusi Kejadian per Provinsi:**\n{lines}"
        )

    if "tren" in q or "setiap tahun" in q or "per tahun" in q:
        yr_counts = df.groupby("Tahun").size().sort_index()
        lines = "\n".join(f"- **{yr}**: {format_int(cnt)} kejadian" for yr, cnt in yr_counts.items())
        peak_yr = int(yr_counts.idxmax())
        return (
            f"**Tren Kejadian Bencana per Tahun di Sumatra:**\n{lines}\n\n"
            f"Tahun dengan jumlah kejadian tertinggi adalah **{peak_yr}** "
            f"(**{format_int(yr_counts.max())}** kejadian)."
        )

    if "meninggal" in q or "hilang" in q or "korban" in q or "mengungsi" in q:
        return (
            f"**Rekapitulasi Dampak Korban Jiwa di Sumatra:**\n"
            f"- **Meninggal:** {format_int(kpis['total_deaths'])} jiwa\n"
            f"- **Hilang:** {format_int(kpis['total_missing'])} jiwa\n"
            f"- **Luka / Sakit:** {format_int(kpis['total_injured'])} jiwa\n"
            f"- **Menderita / Mengungsi:** {format_int(kpis['total_displaced'])} jiwa"
        )

    if "insight" in q or "ringkasan" in q or "pola" in q:
        insights = generate_disaster_insights(df)
        clean_bullets = "\n".join(
            f"- {re.sub(r'<[^>]+>', '', item['text'])}" for item in insights
        )
        return f"**Insight Penting dari Dataset Bencana Sumatra:**\n\n{clean_bullets}"

    # Greetings & help
    if any(w in q.split() for w in ("halo", "hai", "hello", "hi", "pagi", "siang", "sore", "malam")) or "siapa kamu" in q:
        return (
            "Halo! Saya **GeoSiaga AI Assistant**. Anda bisa menanyakan data bencana Sumatra "
            "seperti total kejadian, bencana dominan, statistik per provinsi (misal Lampung/Aceh/Riau), "
            "tren tahunan (2020–2026), dampak korban/kerusakan, atau perbandingan model Machine Learning."
        )

    # Specific disaster category lookup
    for d_type in df[config.TARGET_COL].unique():
        if d_type.lower() in q or ("karhutla" in q and "kebakaran" in d_type.lower()):
            sub = df[df[config.TARGET_COL] == d_type]
            top_prov = sub["Provinsi"].value_counts()
            return (
                f"**Statistik {d_type} di Sumatra:**\n"
                f"- **Total Kejadian:** {format_int(len(sub))} ({len(sub) / len(df) * 100:.1f}% dari seluruh data)\n"
                f"- **Provinsi Terbanyak:** {top_prov.index[0]} ({format_int(top_prov.iloc[0])} kejadian)\n"
                f"- **Korban Meninggal:** {format_int(sub['Meninggal'].sum())} jiwa\n"
                f"- **Menderita/Mengungsi:** {format_int(sub['menderita_mengungsi'].sum())} jiwa"
            )

    return (
        "Maaf, pertanyaan tersebut belum tercakup dalam mode pencarian dataset langsung. "
        "Anda dapat menanyakan hal-hal seperti:\n"
        "- Total kejadian bencana, korban meninggal, atau korban hilang\n"
        "- Jenis bencana paling dominan atau distribusi per provinsi (misal: Lampung, Aceh, Riau)\n"
        "- Tren kejadian bencana per tahun atau tahun tertentu (2020–2026)\n"
        "- Perbandingan performa model ML, Decision Tree vs Random Forest, Naive Bayes, atau Confusion Matrix"
    )


def answer_question(
    question: str,
    df: pd.DataFrame,
    ml_eval: dict[str, Any] | None = None,
) -> tuple[str, str]:
    """
    Answer user question using Groq API or Gemini API if configured,
    otherwise Pandas rule-based fallback.

    Returns (answer_text, mode_used).
    """
    context = build_dataset_context(df, ml_eval)

    groq_resp, groq_err = _call_groq_api(question, context)
    if groq_resp:
        return groq_resp, "Groq API"

    gemini_resp, gemini_err = _call_gemini_api(question, context)
    if gemini_resp:
        return gemini_resp, "Gemini API"

    if groq_err:
        return (
            _answer_rule_based(question, df, ml_eval),
            f"Dataset Rule-Based Engine (Fallback — Groq API {groq_err[:120]})",
        )
    if gemini_err:
        return (
            _answer_rule_based(question, df, ml_eval),
            f"Dataset Rule-Based Engine (Fallback — Gemini API {gemini_err[:120]})",
        )
    return _answer_rule_based(question, df, ml_eval), "Dataset Rule-Based Engine"
