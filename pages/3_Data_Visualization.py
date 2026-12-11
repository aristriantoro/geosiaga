"""Page 3: Dedicated Interactive Data Visualization (Apache ECharts Studio)."""

import streamlit as st

import config
from utils.data_loader import get_dataset, get_period_string
from utils.helpers import format_int, render_category_filter_pills, render_page_header
from utils.visualization import (
    chart_disaster_type_donut,
    chart_disaster_type_hbar,
    chart_event_victim_scatter,
    chart_impact_treemap,
    chart_infrastructure_damage_hbar,
    chart_month_disaster_heatmap,
    chart_province_hbar,
    chart_victim_impact_bar,
    chart_yearly_trend_line,
)

df = get_dataset()
period_str = get_period_string(df)

render_page_header(
    title="Data Visualization Studio",
    subtitle="Visualisasi Business Intelligence interaktif berbasis Apache ECharts untuk pola temporal, dampak, dan distribusi bencana.",
    badge=f"Periode: {period_str} | Gunakan ikon simpan pada sudut kanan atas grafik untuk mengunduh PNG",
)

# Page Filters
with st.expander("Filter Visualisasi", expanded=True):
    c1, c2, c3 = st.columns(3)
    with c1:
        vis_years = st.multiselect(
            "Tahun",
            options=sorted(df["Tahun"].unique().tolist()),
            default=[],
            key="vis_years",
            placeholder="Semua tahun",
        )
    with c2:
        vis_provs = st.multiselect(
            "Provinsi",
            options=sorted(df["Provinsi"].unique().tolist()),
            default=[],
            key="vis_provs",
            placeholder="Semua provinsi",
        )
    with c3:
        vis_types = st.multiselect(
            "Jenis Bencana",
            options=sorted(df[config.TARGET_COL].unique().tolist()),
            default=[],
            key="vis_types",
            placeholder="Semua jenis bencana",
        )

pill_types = render_category_filter_pills("vis_cat_pills", sorted(df[config.TARGET_COL].unique().tolist()))

vis_df = df.copy()
if vis_years:
    vis_df = vis_df[vis_df["Tahun"].isin(vis_years)]
if vis_provs:
    vis_df = vis_df[vis_df["Provinsi"].isin(vis_provs)]
if vis_types:
    vis_df = vis_df[vis_df[config.TARGET_COL].isin(vis_types)]
if pill_types:
    vis_df = vis_df[vis_df[config.TARGET_COL].isin(pill_types)]

if vis_df.empty:
    st.warning("Data kosong untuk filter yang dipilih. Silakan perluas pilihan filter.")
    st.stop()

st.caption(f"Menampilkan visualisasi dari **{format_int(len(vis_df))}** kejadian bencana terpilih.")

# 1 & 2: Horizontal Bar & Donut Chart
col1, col2 = st.columns(2)
with col1:
    chart_disaster_type_hbar(vis_df, key="vis_hbar")
    st.caption("Horizontal Bar Chart: frekuensi absolut setiap kategori bencana alam di Sumatra.")
with col2:
    chart_disaster_type_donut(vis_df, key="vis_donut")
    st.caption("Donut Chart: proporsi persentase kontribusi masing-masing kategori bencana.")

# 3 & 4: Line & Area Yearly Trends
col3, col4 = st.columns(2)
with col3:
    chart_yearly_trend_line(vis_df, area=False, key="vis_line")
    st.caption("Line Chart: fluktuasi jumlah kejadian bencana dari tahun ke tahun.")
with col4:
    chart_yearly_trend_line(vis_df, area=True, key="vis_area")
    st.caption("Area Chart: akumulasi volume kejadian bencana secara tahunan.")

# 5 & 6: Province Ranking & Month-Disaster Heatmap
col5, col6 = st.columns(2)
with col5:
    chart_province_hbar(vis_df, key="vis_prov")
    st.caption("Peringkat 10 provinsi di Sumatra berdasarkan total kejadian bencana.")
with col6:
    chart_month_disaster_heatmap(vis_df, key="vis_heat")
    st.caption("Heatmap: intensitas bulanan untuk mengidentifikasi pola musiman tiap jenis bencana.")

# 7 & 8: Treemap & Scatter Plot
col7, col8 = st.columns(2)
with col7:
    chart_impact_treemap(vis_df, key="vis_tree")
    st.caption("Treemap: perbandingan hierarkis dampak rumah, fasilitas umum, dan korban per kategori bencana.")
with col8:
    chart_event_victim_scatter(vis_df, key="vis_scat")
    st.caption("Scatter Plot: korelasi jumlah kejadian dengan korban jiwa (meninggal, hilang, luka) per provinsi.")

# 9 & 10: Victim Impact & Infrastructure Damage
col9, col10 = st.columns(2)
with col9:
    chart_victim_impact_bar(vis_df, key="vis_victim")
    st.caption("Perbandingan jumlah korban meninggal, hilang, luka/sakit, dan menderita/mengungsi.")
with col10:
    chart_infrastructure_damage_hbar(vis_df, key="vis_infra")
    st.caption("Rekapitulasi kerusakan rumah dan fasilitas publik akibat bencana.")
