"""Page 1: Overview Dashboard (Apache ECharts Edition)."""

import streamlit as st

import config
from utils.data_loader import get_dataset, get_period_string
from utils.eda import compute_kpis, generate_disaster_insights
from utils.helpers import format_int, render_kpi_card, render_page_header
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

render_page_header(
    title="GeoSiaga Disaster Intelligence Dashboard",
    subtitle="Analisis dan visualisasi kejadian bencana alam di wilayah Sumatra menggunakan Apache ECharts.",
    badge=f"Periode Dataset: {period_str} | Total Data: {format_int(len(df))} Kejadian",
)

# Global Filters
with st.expander("Filter Global Dashboard", expanded=True):
    all_years = sorted(df["Tahun"].unique().tolist())
    all_provs = sorted(df["Provinsi"].unique().tolist())
    all_types = sorted(df[config.TARGET_COL].unique().tolist())

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        sel_years = st.multiselect(
            "Tahun",
            options=all_years,
            default=[],
            key="ov_years",
            placeholder="Semua tahun (2020–2026)",
        )
    with c2:
        sel_provs = st.multiselect(
            "Provinsi",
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
            "Jenis Bencana",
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

if filtered_df.empty:
    st.warning(
        "Tidak ada data yang cocok dengan kombinasi filter yang dipilih. "
        "Silakan ubah filter atau klik **Reset Filter**."
    )
    st.stop()

# KPI Cards
kpis = compute_kpis(filtered_df)
k1, k2, k3, k4, k5, k6 = st.columns(6)
with k1:
    render_kpi_card("Total Kejadian", format_int(kpis["total_events"]), "Kejadian tercatat", "navy")
with k2:
    render_kpi_card("Jenis Bencana", format_int(kpis["total_types"]), "Kategori aktif", "blue")
with k3:
    render_kpi_card("Total Provinsi", format_int(kpis["total_provinces"]), "Wilayah Sumatra", "blue")
with k4:
    render_kpi_card("Korban Meninggal", format_int(kpis["total_deaths"]), "Jiwa", "red")
with k5:
    render_kpi_card("Korban Hilang", format_int(kpis["total_missing"]), "Jiwa", "orange")
with k6:
    render_kpi_card("Menderita / Mengungsi", format_int(kpis["total_displaced"]), "Jiwa terdampak", "green")

st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

# Row 1: Horizontal Bar & Donut Chart
col_a, col_b = st.columns(2)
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
