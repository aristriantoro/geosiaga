"""Page 2: Data Exploration & Data Quality."""

from io import BytesIO
import math
import pandas as pd
import streamlit as st

import config
from utils.data_loader import get_dataset, get_period_string
from utils.eda import compute_data_quality
from utils.helpers import format_int, render_kpi_card, render_page_header
from utils.visualization import chart_dtype_donut, chart_missing_values_hbar

df = get_dataset()
period_str = get_period_string(df)

render_page_header(
    title="Data Exploration & Quality",
    subtitle="Eksplorasi tabel interaktif, pencarian, filter multidimensi, ekspor data, dan audit kualitas dataset.",
    badge=f"Dataset Utama: {format_int(len(df))} baris × {df.shape[1]} kolom | {period_str}",
)

tab_explore, tab_quality = st.tabs(["Eksplorasi Tabel Interaktif", "Informasi & Kualitas Dataset"])

with tab_explore:
    with st.expander("Filter & Pencarian Data", expanded=True):
        f1, f2, f3 = st.columns(3)
        with f1:
            search_query = st.text_input(
                "Cari Data (Kabupaten, Provinsi, Nama/Jenis Kejadian)",
                placeholder="Ketik kata kunci...",
            )
            sel_prov = st.multiselect(
                "Filter Provinsi",
                options=sorted(df["Provinsi"].unique().tolist()),
                default=[],
                placeholder="Semua provinsi...",
            )
        with f2:
            avail_kab = sorted(
                (df[df["Provinsi"].isin(sel_prov)] if sel_prov else df)["Kabupaten"].unique().tolist()
            )
            sel_kab = st.multiselect(
                "Filter Kabupaten",
                options=avail_kab,
                default=[],
                placeholder="Semua kabupaten...",
            )
            sel_type = st.multiselect(
                "Filter Jenis Bencana",
                options=sorted(df[config.TARGET_COL].unique().tolist()),
                default=[],
                placeholder="Semua jenis bencana...",
            )
        with f3:
            sel_year = st.multiselect(
                "Filter Tahun",
                options=sorted(df["Tahun"].unique().tolist()),
                default=[],
                placeholder="Semua tahun...",
            )
            min_date = df[config.DATE_COL].min().date()
            max_date = df[config.DATE_COL].max().date()
            date_range = st.date_input(
                "Rentang Tanggal Kejadian",
                value=(min_date, max_date),
                min_value=min_date,
                max_value=max_date,
            )

    exp_df = df.copy()
    if sel_prov:
        exp_df = exp_df[exp_df["Provinsi"].isin(sel_prov)]
    if sel_kab:
        exp_df = exp_df[exp_df["Kabupaten"].isin(sel_kab)]
    if sel_type:
        exp_df = exp_df[exp_df[config.TARGET_COL].isin(sel_type)]
    if sel_year:
        exp_df = exp_df[exp_df["Tahun"].isin(sel_year)]
    if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
        start_d, end_d = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1]) + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)
        exp_df = exp_df[(exp_df[config.DATE_COL] >= start_d) & (exp_df[config.DATE_COL] <= end_d)]

    if search_query.strip():
        q = search_query.strip().lower()
        mask = (
            exp_df["Provinsi"].str.lower().str.contains(q, na=False)
            | exp_df["Kabupaten"].str.lower().str.contains(q, na=False)
            | exp_df[config.TARGET_COL].str.lower().str.contains(q, na=False)
            | exp_df["Nama Kejadian"].str.lower().str.contains(q, na=False)
        )
        exp_df = exp_df[mask]

    # Sorting & Pagination Controls
    s1, s2, s3 = st.columns([2, 1, 1])
    with s1:
        sort_col = st.selectbox("Urutkan Berdasarkan Kolom", options=list(exp_df.columns), index=2)
    with s2:
        sort_asc = st.selectbox("Arah Urutan", options=["Terbaru / Menurun", "Terlama / Menaik"]) == "Terlama / Menaik"
    with s3:
        page_size = st.selectbox("Baris per Halaman", options=[25, 50, 100, 250], index=1)

    if exp_df.empty:
        st.warning("Tidak ada baris yang memenuhi kriteria pencarian/filter.")
    else:
        exp_df = exp_df.sort_values(by=sort_col, ascending=sort_asc, kind="mergesort")
        total_rows = len(exp_df)
        total_pages = max(1, math.ceil(total_rows / page_size))

        p1, p2 = st.columns([1, 3])
        with p1:
            page_num = st.number_input("Halaman", min_value=1, max_value=total_pages, value=1, step=1)
        with p2:
            st.caption(f"Menampilkan halaman {page_num} dari {total_pages} (Total hasil filter: {format_int(total_rows)} baris)")

        start_idx = (page_num - 1) * page_size
        end_idx = start_idx + page_size
        st.dataframe(exp_df.iloc[start_idx:end_idx], use_container_width=True, height=460)

        # Download Buttons
        d1, d2, _ = st.columns([1, 1, 3])
        with d1:
            csv_bytes = exp_df.to_csv(index=False).encode("utf-8-sig")
            st.download_button(
                "Unduh CSV",
                data=csv_bytes,
                file_name="geosiaga_filtered_data.csv",
                mime="text/csv",
                use_container_width=True,
            )
        with d2:
            xlsx_buf = BytesIO()
            with pd.ExcelWriter(xlsx_buf, engine="openpyxl") as writer:
                exp_df.to_excel(writer, index=False, sheet_name="FilteredData")
            st.download_button(
                "Unduh Excel (.xlsx)",
                data=xlsx_buf.getvalue(),
                file_name="geosiaga_filtered_data.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )

with tab_quality:
    dq = compute_data_quality(df)

    q1, q2, q3, q4, q5 = st.columns(5)
    with q1:
        render_kpi_card("Jumlah Baris", format_int(dq["n_rows"]), "Total observasi", "navy")
    with q2:
        render_kpi_card("Jumlah Kolom", format_int(dq["n_cols"]), "Atribut dataset", "blue")
    with q3:
        render_kpi_card("Kelengkapan Data", f"{dq['completeness_pct']:.2f}%", "Sel terisi valid", "green")
    with q4:
        render_kpi_card("Missing Values", format_int(dq["total_missing"]), "Total sel kosong", "orange")
    with q5:
        render_kpi_card("Duplikasi Baris", format_int(dq["duplicate_rows"]), "Baris identik", "blue")

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)

    c_left, c_right = st.columns(2)
    with c_left:
        chart_missing_values_hbar(dq["missing_df"], key="dq_missing")
    with c_right:
        chart_dtype_donut(dq["dtype_df"], key="dq_dtype")

    st.subheader("Skema & Pemeriksaan Kolom")
    st.dataframe(dq["missing_df"], use_container_width=True, height=340)

    st.subheader("Statistik Deskriptif Kolom Numerik")
    st.dataframe(df.describe().transpose(), use_container_width=True)
