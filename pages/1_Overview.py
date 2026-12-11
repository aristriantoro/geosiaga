"""Page 1: Overview Dashboard (Disaster Intelligence UI)."""

import streamlit as st

import config
from utils.data_loader import get_dataset, get_period_string
from utils.eda import compute_kpis, generate_disaster_insights
from utils.helpers import format_int, render_category_filter_pills, render_kpi_card, render_page_header
from utils.visualization import (
    chart_disaster_type_donut,
    chart_disaster_type_hbar,
    chart_event_victim_scatter,
    chart_impact_treemap,
    chart_infrastructure_damage_hbar,
    chart_month_disaster_heatmap,
    chart_monthly_trend_area,
    chart_province_hbar,
    chart_top_regencies_hbar,
    chart_victim_impact_bar,
    chart_yearly_trend_line,
)

df = get_dataset()
period_str = get_period_string(df)
base_kpis = compute_kpis(df)

render_page_header(
    title="GeoSiaga Disaster Intelligence Dashboard",
    subtitle=(
        "Sistem kecerdasan buatan berbasis Decision Tree, Random Forest, dan Naive Bayes "
        "untuk mengklasifikasikan 8 jenis bencana alam di Sumatra, dilengkapi visualisasi interaktif, "
        "peta spasial, serta asisten chatbot AI pendukung mitigasi."
    ),
    badge=f"Periode Dataset: {period_str}",
    secondary_badge=f"Total Data: {format_int(len(df))} Kejadian • {base_kpis['total_provinces']} Provinsi Sumatra",
    mini_stats=[
        ("Total Kejadian", format_int(len(df)), "Data historis tercatat"),
        ("Target Klasifikasi", f"{base_kpis['total_types']} Kelas", "Kategori bencana alam"),
        ("Cakupan Wilayah", f"{base_kpis['total_provinces']} Provinsi", "Pulau Sumatra"),
        ("Jiwa Terdampak", format_int(base_kpis["total_displaced"]), "Menderita / mengungsi"),
    ],
)

# Quick Action Navigation Row
nav1, nav2, nav3, _ = st.columns([1.2, 1.2, 1.2, 1.4])
with nav1:
    if st.button("Data Visualization Studio", icon=":material/bar_chart:", use_container_width=True, type="primary"):
        st.switch_page("pages/3_Data_Visualization.py")
with nav2:
    if st.button("Peta Persebaran Bencana", icon=":material/map:", use_container_width=True):
        st.switch_page("pages/6_Geospatial_Map.py")
with nav3:
    if st.button("Simulasi Prediksi AI", icon=":material/online_prediction:", use_container_width=True):
        st.switch_page("pages/5_Prediction.py")

st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)

# Global Filters
with st.expander("Filter Global Dashboard Sumatra", expanded=True):
    all_years = sorted(df["Tahun"].unique().tolist())
    all_provs = sorted(df["Provinsi"].unique().tolist())
    all_types = sorted(df[config.TARGET_COL].unique().tolist())

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        sel_years = st.multiselect(
            "Tahun Kejadian",
            options=all_years,
            default=[],
            key="ov_years",
            placeholder="Semua tahun (2020–2026)",
        )
    with c2:
        sel_provs = st.multiselect(
            "Provinsi di Sumatra",
            options=all_provs,
            default=[],
            key="ov_provs",
            placeholder="Semua provinsi (10)",
        )
    with c3:
        avail_kabs = (
            sorted(df[df["Provinsi"].isin(sel_provs)]["Kabupaten"].unique().tolist())
            if sel_provs
            else sorted(df["Kabupaten"].unique().tolist())
        )
        sel_kabs = st.multiselect(
            "Kabupaten/Kota (Opsional)",
            options=avail_kabs,
            default=[],
            key="ov_kabs",
            placeholder="Semua kabupaten/kota",
        )
    with c4:
        sel_types = st.multiselect(
            "Jenis Bencana Alam",
            options=all_types,
            default=[],
            key="ov_types",
            placeholder="Semua jenis bencana (8)",
        )

    if st.button("Reset Filter", key="ov_reset", type="secondary"):
        st.session_state["ov_years"] = []
        st.session_state["ov_provs"] = []
        st.session_state["ov_kabs"] = []
        st.session_state["ov_types"] = []
        st.rerun()

# Category Filter Pills (with icons)
pill_types = render_category_filter_pills("ov_cat_pills", sorted(df[config.TARGET_COL].unique().tolist()))

# Apply filters (empty selection = all)
filtered_df = df.copy()
if sel_years:
    filtered_df = filtered_df[filtered_df["Tahun"].isin(sel_years)]
if sel_provs:
    filtered_df = filtered_df[filtered_df["Provinsi"].isin(sel_provs)]
if sel_kabs:
    filtered_df = filtered_df[filtered_df["Kabupaten"].isin(sel_kabs)]
if sel_types:
    filtered_df = filtered_df[filtered_df[config.TARGET_COL].isin(sel_types)]
if pill_types:
    filtered_df = filtered_df[filtered_df[config.TARGET_COL].isin(pill_types)]

if filtered_df.empty:
    st.warning(
        "Tidak ada data yang cocok dengan kombinasi filter yang dipilih. "
        "Silakan ubah filter atau klik **Reset Filter**."
    )
    st.stop()

# 6 KPI Cards matching reference accents + icons
kpis = compute_kpis(filtered_df)
k1, k2, k3, k4, k5, k6 = st.columns(6)
with k1:
    render_kpi_card("Total Kejadian", format_int(kpis["total_events"]), "Kejadian tercatat", "navy", icon="📊")
with k2:
    render_kpi_card("Jenis Bencana", format_int(kpis["total_types"]), "Kategori aktif", "blue", icon="🗂️")
with k3:
    render_kpi_card("Total Provinsi", format_int(kpis["total_provinces"]), "Wilayah Sumatra", "indigo", icon="🗺️")
with k4:
    render_kpi_card("Korban Meninggal", format_int(kpis["total_deaths"]), "Jiwa", "red", icon="🕯️")
with k5:
    render_kpi_card("Korban Hilang", format_int(kpis["total_missing"]), "Jiwa", "orange", icon="🔍")
with k6:
    render_kpi_card("Menderita / Mengungsi", format_int(kpis["total_displaced"]), "Jiwa terdampak", "green", icon="🏘️")

st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

# Row 1: 7/5 Asymmetric Grid (Horizontal Bar & Donut Chart)
col_a, col_b = st.columns([7, 5])
with col_a:
    chart_disaster_type_hbar(filtered_df, key="ov_hbar")
with col_b:
    chart_disaster_type_donut(filtered_df, key="ov_donut")

# Row 2: Yearly Line & Monthly Area
col_c, col_d = st.columns(2)
with col_c:
    chart_yearly_trend_line(filtered_df, area=False, key="ov_yearly")
with col_d:
    chart_monthly_trend_area(filtered_df, key="ov_monthly")

# Row 3: Province & Top 10 Regencies
col_e, col_f = st.columns(2)
with col_e:
    chart_province_hbar(filtered_df, key="ov_prov")
with col_f:
    chart_top_regencies_hbar(filtered_df, top_n=10, key="ov_kab")

# Row 4: Treemap Dampak & Scatter Kejadian vs Korban
col_g, col_h = st.columns(2)
with col_g:
    chart_impact_treemap(filtered_df, key="ov_treemap")
with col_h:
    chart_event_victim_scatter(filtered_df, key="ov_scatter")

# Row 5: Victim Impact & Infrastructure Damage
col_i, col_j = st.columns(2)
with col_i:
    chart_victim_impact_bar(filtered_df, key="ov_victim")
with col_j:
    chart_infrastructure_damage_hbar(filtered_df, key="ov_infra")

# Row 6: Month vs Disaster Heatmap
chart_month_disaster_heatmap(filtered_df, key="ov_heatmap")

# Automated Disaster Insights
st.subheader("Disaster Insights")
insights = generate_disaster_insights(filtered_df)
for item in insights:
    css_cls = "insight-item"
    if item["level"] == "warn":
        css_cls += " warn"
    elif item["level"] == "danger":
        css_cls += " danger"
    st.markdown(f'<div class="{css_cls}">{item["text"]}</div>', unsafe_allow_html=True)
