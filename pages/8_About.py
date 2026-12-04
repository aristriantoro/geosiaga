"""Page 8: About GeoSiaga Application."""

import streamlit as st

import config
from utils.data_loader import get_dataset, get_period_string
from utils.helpers import format_int, render_page_header

df = get_dataset()
period_str = get_period_string(df)

render_page_header(
    title=f"Tentang {config.APP_NAME}",
    subtitle=config.APP_TAGLINE,
    badge=config.APP_SUBTITLE,
)

col1, col2 = st.columns([1.4, 1])

with col1:
    st.markdown(
        f"""
        <div class="surface-card">
            <h3 style="margin-top:0;color:#0B1F3A;">Deskripsi Aplikasi</h3>
            <p>
                <strong>{config.APP_NAME}</strong> merupakan platform analisis dan visualisasi klasifikasi
                jenis bencana alam di wilayah Sumatra menggunakan algoritma
                <strong>Decision Tree</strong>, <strong>Random Forest</strong>, dan
                <strong>Gaussian Naive Bayes</strong>.
            </p>
            <p>
                <strong>Judul Penelitian:</strong><br>
                <em>"{config.RESEARCH_TITLE}"</em>
            </p>
            <h4 style="color:#0B1F3A;">Tujuan</h4>
            <ul>
                <li>Membantu mahasiswa, peneliti, akademisi, dan pemangku kepentingan memahami distribusi, tren, karakteristik, dan pola kejadian bencana alam di Sumatra.</li>
                <li>Menyediakan evaluasi komparatif yang objektif antaralgoritma klasifikasi Machine Learning.</li>
                <li>Menyajikan asisten AI berbasis data aktual sebagai informasi pendukung mitigasi bencana.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col2:
    st.markdown(
        f"""
        <div class="surface-card">
            <h3 style="margin-top:0;color:#0B1F3A;">Metodologi & Dataset</h3>
            <p><strong>Tahapan Metode:</strong></p>
            <ul>
                <li>Data Preprocessing & Validasi Skema</li>
                <li>Exploratory Data Analysis (EDA)</li>
                <li>Klasifikasi: Decision Tree, Random Forest, Naive Bayes</li>
                <li>Evaluasi Model (Accuracy, Precision, Recall, F1-Score, Confusion Matrix)</li>
                <li>Visualisasi Data Interaktif & Pemetaan Geografis</li>
            </ul>
            <hr style="border:none;border-top:1px solid #E2E8F0;">
            <p><strong>Informasi Dataset Aktual:</strong></p>
            <ul>
                <li><strong>File:</strong> <code>data/{config.DATA_FILENAME}</code></li>
                <li><strong>Periode:</strong> {period_str}</li>
                <li><strong>Jumlah Baris:</strong> {format_int(len(df))} kejadian</li>
                <li><strong>Jumlah Kolom:</strong> {df.shape[1]} atribut</li>
                <li><strong>Wilayah:</strong> {df['Provinsi'].nunique()} provinsi di Sumatra</li>
                <li><strong>Kategori Bencana:</strong> {df[config.TARGET_COL].nunique()} kategori</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )
