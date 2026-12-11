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
from utils.helpers import format_int, render_category_filter_pills, render_page_header

df = get_dataset()
period_str = get_period_string(df)

render_page_header(
    title="Peta Geospasial Kerawanan Bencana Sumatra",
    subtitle="Pemetaan distribusi kejadian bencana alam per provinsi di wilayah Sumatra dengan lapisan peta interaktif.",
    badge="10 Provinsi Sumatra",
    secondary_badge=f"Periode: {period_str}",
)

# Filters & Basemap Switcher
with st.expander("Filter Peta & Lapisan Geografis", expanded=True):
    c1, c2, c3, c4 = st.columns(4)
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
    with c4:
        sel_basemap = st.selectbox(
            "Lapisan Peta (Basemap)",
            options=["Esri Satellite", "OpenStreetMap", "Topografi (OpenTopoMap)"],
            index=0,
        )

pill_types = render_category_filter_pills("map_cat_pills", sorted(df[config.TARGET_COL].unique().tolist()))

map_df = df.copy()
if map_years:
    map_df = map_df[map_df["Tahun"].isin(map_years)]
if map_provs:
    map_df = map_df[map_df["Provinsi"].isin(map_provs)]
if map_types:
    map_df = map_df[map_df[config.TARGET_COL].isin(map_types)]
if pill_types:
    map_df = map_df[map_df[config.TARGET_COL].isin(pill_types)]

if map_df.empty:
    st.warning("Tidak ada data kejadian untuk kombinasi filter peta saat ini.")
    st.stop()

prov_stats = aggregate_province_stats(map_df)
folium_map, map_mode = build_sumatra_folium_map(prov_stats, basemap=sel_basemap)

if map_mode == "centroid":
    st.caption(
        "Catatan Spasial: Titik radar merepresentasikan centroid administratif tingkat provinsi "
        "(dataset tidak memiliki kolom koordinat latitude/longitude kejadian)."
    )
else:
    st.success("Menampilkan peta **Choropleth** berdasarkan batas administratif provinsi dari `geo_data/`.")

map_col, info_col = st.columns([7, 5], gap="medium")
with map_col:
    st_folium(folium_map, width=None, height=540, returned_objects=[])

with info_col:
    # Synchronized Provincial Telemetry Panel
    sel_prov_detail = st.selectbox(
        "Panel Telemetri Wilayah Provinsi",
        options=prov_stats["Provinsi"].tolist(),
        index=0,
    )
    row = prov_stats[prov_stats["Provinsi"] == sel_prov_detail].iloc[0]
    total_all = int(prov_stats["Jumlah Kejadian"].sum())
    share_pct = (int(row["Jumlah Kejadian"]) / total_all * 100) if total_all else 0.0
    coords = config.PROVINCE_CENTROIDS.get(sel_prov_detail, (0.0, 0.0))

    st.markdown(
        f"""
        <div class="surface-card">
            <div style="font-family:'JetBrains Mono',monospace;font-size:0.68rem;font-weight:700;color:#2563EB;text-transform:uppercase;">Telemetri Spasial Provinsi</div>
            <h3 style="margin:0.2rem 0 0.1rem 0;color:#0B1A33;">{sel_prov_detail}</h3>
            <div style="font-family:'JetBrains Mono',monospace;font-size:0.72rem;color:#64748B;margin-bottom:0.8rem;">Centroid Administratif: {coords[0]:.4f}, {coords[1]:.4f}</div>
            <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:0.5rem;margin-bottom:0.85rem;">
                <div style="background:#F8FAFC;border:1px solid #E2E8F0;border-radius:10px;padding:0.55rem;">
                    <div style="font-size:0.7rem;color:#64748B;">Kejadian</div>
                    <div style="font-family:'JetBrains Mono',monospace;font-weight:700;font-size:1.05rem;color:#0B1A33;">{format_int(row['Jumlah Kejadian'])}</div>
                </div>
                <div style="background:#F8FAFC;border:1px solid #E2E8F0;border-radius:10px;padding:0.55rem;">
                    <div style="font-size:0.7rem;color:#64748B;">Kontribusi</div>
                    <div style="font-family:'JetBrains Mono',monospace;font-weight:700;font-size:1.05rem;color:#2563EB;">{share_pct:.1f}%</div>
                </div>
                <div style="background:#F8FAFC;border:1px solid #E2E8F0;border-radius:10px;padding:0.55rem;">
                    <div style="font-size:0.7rem;color:#64748B;">Meninggal</div>
                    <div style="font-family:'JetBrains Mono',monospace;font-weight:700;font-size:1.05rem;color:#E11D48;">{format_int(row['Meninggal'])}</div>
                </div>
            </div>
            <div style="background:#0B1A33;color:#FFFFFF;border-radius:10px;padding:0.75rem 0.9rem;font-size:0.82rem;">
                <div style="color:#FCD34D;font-weight:700;font-size:0.72rem;text-transform:uppercase;">Bencana Dominan</div>
                <div style="font-weight:700;font-size:0.95rem;margin-top:0.15rem;">{row['Dominan']}</div>
                <div style="color:#CBD5E1;font-size:0.76rem;margin-top:0.2rem;">Terdampak/Mengungsi: {format_int(row['Menderita/Mengungsi'])} jiwa</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    plot_province_ranking_fallback(prov_stats)

st.subheader("Rekapitulasi Statistik per Provinsi")
display_stats = prov_stats.copy()
for col_name in ["Jumlah Kejadian", "Meninggal", "Hilang", "Menderita/Mengungsi"]:
    display_stats[col_name] = display_stats[col_name].apply(format_int)
st.dataframe(display_stats, use_container_width=True, hide_index=True)
