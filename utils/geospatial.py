"""Geospatial aggregation and Folium map builder for Sumatra provinces."""

import json
from pathlib import Path
import folium
import pandas as pd

import config
from utils.helpers import format_int
from utils.visualization import _COMMON_TITLE_STYLE, _COMMON_TOOLBOX, _COMMON_TOOLTIP_STYLE, render_echart


def aggregate_province_stats(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate disaster counts, dominant type, and human impact per province."""
    if df.empty:
        return pd.DataFrame(
            columns=[
                "Provinsi",
                "Jumlah Kejadian",
                "Dominan",
                "Meninggal",
                "Hilang",
                "Menderita/Mengungsi",
            ]
        )

    grouped = (
        df.groupby("Provinsi")
        .agg(
            **{
                "Jumlah Kejadian": (config.TARGET_COL, "count"),
                "Dominan": (config.TARGET_COL, lambda s: s.value_counts().index[0]),
                "Meninggal": ("Meninggal", "sum"),
                "Hilang": ("Hilang", "sum"),
                "Menderita/Mengungsi": ("menderita_mengungsi", "sum"),
            }
        )
        .reset_index()
        .sort_values("Jumlah Kejadian", ascending=False)
    )
    return grouped


def find_local_geojson() -> Path | None:
    """Check geo_data/ for a Sumatra or Indonesia provinces GeoJSON file."""
    if not config.GEO_DATA_DIR.exists():
        return None
    for ext in ("*.geojson", "*.json"):
        files = list(config.GEO_DATA_DIR.glob(ext))
        if files:
            return files[0]
    return None


def _risk_color(count: int, max_count: int) -> str:
    """Return hex color tier based on event count relative to max."""
    if max_count <= 0:
        return "#2563EB"
    ratio = count / max_count
    if ratio >= 0.70:
        return "#DC2626"  # High
    if ratio >= 0.40:
        return "#F59E0B"  # Medium
    return "#2563EB"      # Low-Moderate


def build_sumatra_folium_map(
    prov_stats: pd.DataFrame,
    basemap: str = "OpenStreetMap",
) -> tuple[folium.Map, str]:
    """
    Build a Folium map of Sumatra.

    Uses a valid GeoJSON choropleth if present in geo_data/, otherwise falls back
    to administrative province centroids with an explicit disclaimer.
    Returns (folium_map, mode_used).
    """
    basemap_configs = {
        "OpenStreetMap": {"tiles": "OpenStreetMap", "attr": None},
        "Esri Satellite": {
            "tiles": "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
            "attr": "Tiles &copy; Esri &mdash; GeoSiaga GIS",
        },
        "Topografi (OpenTopoMap)": {
            "tiles": "https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png",
            "attr": "&copy; OpenTopoMap",
        },
    }
    bm = basemap_configs.get(basemap, basemap_configs["OpenStreetMap"])
    map_kwargs: dict = {
        "location": [-0.5, 101.5],
        "zoom_start": 5.5,
        "tiles": bm["tiles"],
        "control_scale": True,
    }
    if bm["attr"]:
        map_kwargs["attr"] = bm["attr"]

    m = folium.Map(**map_kwargs)

    geojson_path = find_local_geojson()
    if geojson_path is not None:
        try:
            geo_data = json.loads(geojson_path.read_text(encoding="utf-8"))
            # Detect province property key
            sample_props = geo_data["features"][0]["properties"]
            prop_key = next(
                (k for k in ("Provinsi", "PROVINSI", "Propinsi", "name", "NAME_1") if k in sample_props),
                list(sample_props.keys())[0],
            )
            folium.Choropleth(
                geo_data=geo_data,
                name="Kejadian Bencana per Provinsi",
                data=prov_stats,
                columns=["Provinsi", "Jumlah Kejadian"],
                key_on=f"feature.properties.{prop_key}",
                fill_color="YlOrRd",
                fill_opacity=0.72,
                line_opacity=0.4,
                legend_name="Jumlah Kejadian Bencana",
                nan_fill_color="#E2E8F0",
            ).add_to(m)
            return m, "choropleth"
        except Exception:
            pass

    # Fallback: Administrative province centroids (clearly labeled)
    max_count = int(prov_stats["Jumlah Kejadian"].max()) if not prov_stats.empty else 1

    for _, row in prov_stats.iterrows():
        prov = row["Provinsi"]
        coords = config.PROVINCE_CENTROIDS.get(prov)
        if not coords:
            continue

        count = int(row["Jumlah Kejadian"])
        color = _risk_color(count, max_count)
        radius = 10 + (count / max(max_count, 1)) * 22

        popup_html = f"""
        <div style="font-family:Inter,sans-serif;min-width:210px;">
            <h4 style="margin:0 0 6px 0;color:#0B1F3A;">{prov}</h4>
            <p style="margin:2px 0;font-size:12px;"><b>Total Kejadian:</b> {format_int(count)}</p>
            <p style="margin:2px 0;font-size:12px;"><b>Bencana Dominan:</b> {row['Dominan']}</p>
            <p style="margin:2px 0;font-size:12px;"><b>Meninggal:</b> {format_int(row['Meninggal'])} jiwa</p>
            <p style="margin:2px 0;font-size:12px;"><b>Hilang:</b> {format_int(row['Hilang'])} jiwa</p>
            <p style="margin:2px 0;font-size:12px;"><b>Mengungsi/Terdampak:</b> {format_int(row['Menderita/Mengungsi'])} jiwa</p>
            <hr style="margin:6px 0;border:none;border-top:1px solid #E2E8F0;">
            <span style="font-size:10px;color:#64748B;">
                Titik merupakan centroid administratif provinsi, bukan lokasi kejadian aktual.
            </span>
        </div>
        """

        folium.CircleMarker(
            location=coords,
            radius=radius,
            color=color,
            weight=2,
            fill=True,
            fill_color=color,
            fill_opacity=0.65,
            tooltip=f"{prov}: {format_int(count)} kejadian",
            popup=folium.Popup(popup_html, max_width=280),
        ).add_to(m)

    # Add HTML Legend
    legend_html = """
    <div style="position:fixed;bottom:24px;left:24px;z-index:9999;background:white;
                padding:10px 14px;border-radius:8px;border:1px solid #CBD5E1;
                box-shadow:0 2px 8px rgba(0,0,0,0.12);font-family:Inter,sans-serif;font-size:12px;">
        <div style="font-weight:700;color:#0B1F3A;margin-bottom:6px;">Intensitas Kejadian (Centroid Provinsi)</div>
        <div><span style="display:inline-block;width:11px;height:11px;border-radius:50%;background:#DC2626;margin-right:6px;"></span>Tinggi (&ge; 70% maks)</div>
        <div><span style="display:inline-block;width:11px;height:11px;border-radius:50%;background:#F59E0B;margin-right:6px;"></span>Sedang (40% – 69% maks)</div>
        <div><span style="display:inline-block;width:11px;height:11px;border-radius:50%;background:#2563EB;margin-right:6px;"></span>Rendah – Menengah (&lt; 40% maks)</div>
    </div>
    """
    m.get_root().html.add_child(folium.Element(legend_html))
    return m, "centroid"


def plot_province_ranking_fallback(prov_stats: pd.DataFrame) -> None:
    """Render an interactive Apache ECharts province ranking horizontal bar chart."""
    ordered = prov_stats.sort_values("Jumlah Kejadian", ascending=True)
    labels = ordered["Provinsi"].tolist()
    vals = [
        {
            "value": int(r["Jumlah Kejadian"]),
            "dominan": r["Dominan"],
        }
        for _, r in ordered.iterrows()
    ]
    options = {
        "title": {**_COMMON_TITLE_STYLE, "text": "Peringkat Kejadian Bencana per Provinsi"},
        "tooltip": {**_COMMON_TOOLTIP_STYLE, "trigger": "axis", "axisPointer": {"type": "shadow"}},
        "toolbox": _COMMON_TOOLBOX,
        "grid": {"left": "3%", "right": "14%", "top": 52, "bottom": 20, "containLabel": True},
        "xAxis": {"type": "value", "axisLabel": {"color": "#334155"}},
        "yAxis": {"type": "category", "data": labels, "axisLabel": {"color": "#172B4D", "fontSize": 11}},
        "series": [
            {
                "name": "Jumlah Kejadian",
                "type": "bar",
                "data": vals,
                "barMaxWidth": 22,
                "itemStyle": {"color": "#2563EB", "borderRadius": [0, 6, 6, 0]},
                "label": {"show": True, "position": "right", "color": "#0B1F3A", "fontWeight": 600},
            }
        ],
    }
    render_echart(options, height=450, key="geo_prov_rank")
