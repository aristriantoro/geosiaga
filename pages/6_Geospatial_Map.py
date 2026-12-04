"""Page 6: Geospatial Map Visualization for Sumatra."""

import streamlit as st
from streamlit_folium import st_folium

import config
from utils.data_loader import get_dataset, get_period_string
from utils.geospatial import (
    aggregate_province_stats,
    build_sumatra_folium_map,
    plot_province_ranking_fallback,
)
from utils.helpers import format_int, render_page_header

df = get_dataset()
period_str = get_period_string(df)

render_page_header(
    title="Geospatial Distribution Map",
    subtitle="Pemetaan distribusi kejadian bencana alam per provinsi di wilayah Sumatra.",
    badge=f"10 Provinsi Sumatra | Periode: {period_str}",
)

# Filters
with st.expander("Filter Peta Geografis", expanded=True):
    c1, c2, c3 = st.columns(3)
    with c1:
        map_years = st.multiselect(
            "Filter Tahun",
            options=sorted(df["Tahun"].unique().tolist()),
            default=[],
            key="map_years",
            placeholder="Semua tahun",
        )
    with c2:
        map_provs = st.multiselect(
            "Filter Provinsi",
            options=sorted(df["Provinsi"].unique().tolist()),
            default=[],
            key="map_provs",
            placeholder="Semua provinsi",
        )
    with c3:
        map_types = st.multiselect(
            "Filter Jenis Bencana",
            options=sorted(df[config.TARGET_COL].unique().tolist()),
            default=[],
            key="map_types",
            placeholder="Semua jenis bencana",
        )

map_df = df.copy()
if map_years:
    map_df = map_df[map_df["Tahun"].isin(map_years)]
if map_provs:
    map_df = map_df[map_df["Provinsi"].isin(map_provs)]
if map_types:
    map_df = map_df[map_df[config.TARGET_COL].isin(map_types)]

if map_df.empty:
    st.warning("Tidak ada data kejadian untuk kombinasi filter peta saat ini.")
    st.stop()

prov_stats = aggregate_province_stats(map_df)
folium_map, map_mode = build_sumatra_folium_map(prov_stats)

if map_mode == "centroid":
    st.info(
        "**Catatan Data Geografis:** Dataset utama tidak memiliki kolom koordinat *latitude* dan *longitude*. "
        "Titik pada peta merepresentasikan **centroid administratif tingkat provinsi** (bukan lokasi kejadian tepat). "
        "Anda dapat meletakkan file batas provinsi `.geojson` di folder `geo_data/` untuk mengaktifkan mode *choropleth*."
    )
else:
    st.success("Menampilkan peta **Choropleth** berdasarkan batas administratif provinsi dari `geo_data/`.")

map_col, chart_col = st.columns([1.35, 1])
with map_col:
    st_folium(folium_map, width=None, height=520, returned_objects=[])
with chart_col:
    plot_province_ranking_fallback(prov_stats)

st.subheader("Rekapitulasi Statistik per Provinsi")
display_stats = prov_stats.copy()
for col_name in ["Jumlah Kejadian", "Meninggal", "Hilang", "Menderita/Mengungsi"]:
    display_stats[col_name] = display_stats[col_name].apply(format_int)
st.dataframe(display_stats, use_container_width=True, hide_index=True)
