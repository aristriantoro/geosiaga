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
        return "#10B981"
    ratio = count / max_count
    if ratio >= 0.70:
        return "#E11D48"  # Ekstrem
    if ratio >= 0.40:
        return "#F59E0B"  # Tinggi
    return "#10B981"      # Sedang


def build_sumatra_folium_map(
    prov_stats: pd.DataFrame,
    basemap: str = "Esri Satellite",
) -> tuple[folium.Map, str]:
    """
    Build a Folium map of Sumatra with animated radar markers.

    Uses a valid GeoJSON choropleth if present in geo_data/, otherwise falls back
    to administrative province centroids with animated pulsing radar pins and an explicit disclaimer.
    Returns (folium_map, mode_used).
    """
    basemap_configs = {
        "Esri Satellite": {
            "tiles": "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
            "attr": "Tiles &copy; Esri &mdash; GeoSiaga GIS",
        },
        "OpenStreetMap": {"tiles": "OpenStreetMap", "attr": None},
        "Topografi (OpenTopoMap)": {
            "tiles": "https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png",
            "attr": "&copy; OpenTopoMap",
        },
    }
    bm = basemap_configs.get(basemap, basemap_configs["Esri Satellite"])
    map_kwargs: dict = {
        "location": [-0.5, 101.5],
        "zoom_start": 5.5,
        "tiles": bm["tiles"],
        "control_scale": True,
    }
    if bm["attr"]:
        map_kwargs["attr"] = bm["attr"]

    m = folium.Map(**map_kwargs)

    # Inject pulsing radar CSS & dark-navy popup styles into Folium HTML head
    radar_css = """
    <style>
        .radar-pin-wrap {
            position: relative;
            width: 32px;
            height: 32px;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        .radar-pin-pulse {
            position: absolute;
            width: 32px;
            height: 32px;
            border-radius: 9999px;
            opacity: 0.65;
            animation: radarPing 2s cubic-bezier(0, 0, 0.2, 1) infinite;
        }
        .radar-pin-core {
            position: relative;
            width: 14px;
            height: 14px;
            border-radius: 9999px;
            border: 2.5px solid #FFFFFF;
            box-shadow: 0 2px 8px rgba(0,0,0,0.75);
            z-index: 2;
        }
        @keyframes radarPing {
            0% { transform: scale(0.7); opacity: 0.85; }
            80%, 100% { transform: scale(2.3); opacity: 0; }
        }
        .leaflet-popup-content-wrapper {
            background: #0B1A33 !important;
            color: #F8FAFC !important;
            border-radius: 14px !important;
            border: 1px solid rgba(255,255,255,0.2);
            box-shadow: 0 14px 30px rgba(0,0,0,0.45) !important;
        }
        .leaflet-popup-tip {
            background: #0B1A33 !important;
        }
        .leaflet-popup-close-button {
            color: #94A3B8 !important;
        }
    </style>
    """
    m.get_root().header.add_child(folium.Element(radar_css))

    geojson_path = find_local_geojson()
    if geojson_path is not None:
        try:
            geo_data = json.loads(geojson_path.read_text(encoding="utf-8"))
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

    # Fallback: Administrative province centroids with animated pulsing radar pins
    max_count = int(prov_stats["Jumlah Kejadian"].max()) if not prov_stats.empty else 1

    for _, row in prov_stats.iterrows():
        prov = row["Provinsi"]
        coords = config.PROVINCE_CENTROIDS.get(prov)
        if not coords:
            continue

        count = int(row["Jumlah Kejadian"])
        color = _risk_color(count, max_count)

        popup_html = f"""
        <div style="font-family:'Plus Jakarta Sans',sans-serif;min-width:215px;">
            <div style="font-weight:800;font-size:14px;color:#FCD34D;margin-bottom:6px;">{prov}</div>
            <div style="font-size:12px;margin:2px 0;"><b>Total Kejadian:</b> {format_int(count)}</div>
            <div style="font-size:12px;margin:2px 0;"><b>Bencana Dominan:</b> {row['Dominan']}</div>
            <div style="font-size:12px;margin:2px 0;"><b>Meninggal:</b> {format_int(row['Meninggal'])} jiwa</div>
            <div style="font-size:12px;margin:2px 0;"><b>Hilang:</b> {format_int(row['Hilang'])} jiwa</div>
            <div style="font-size:12px;margin:2px 0;"><b>Terdampak:</b> {format_int(row['Menderita/Mengungsi'])} jiwa</div>
            <hr style="margin:6px 0;border:none;border-top:1px solid rgba(255,255,255,0.18);">
            <span style="font-size:10px;color:#94A3B8;">
                Centroid administratif provinsi (bukan koordinat titik kejadian).
            </span>
        </div>
        """

        # Translucent coverage halo
        folium.Circle(
            location=coords,
            radius=max(26000, count * 52),
            color=color,
            weight=1.5,
            fill=True,
            fill_color=color,
            fill_opacity=0.22,
        ).add_to(m)

        # Animated pulsing radar pin
        radar_icon = folium.DivIcon(
            icon_size=(32, 32),
            icon_anchor=(16, 16),
            html=(
                f'<div class="radar-pin-wrap">'
                f'<div class="radar-pin-pulse" style="background:{color};"></div>'
                f'<div class="radar-pin-core" style="background:{color};"></div>'
                f'</div>'
            ),
        )
        folium.Marker(
            location=coords,
            icon=radar_icon,
            tooltip=f"{prov}: {format_int(count)} kejadian ({row['Dominan']})",
            popup=folium.Popup(popup_html, max_width=290),
        ).add_to(m)

    # Dark Navy Legend
    legend_html = """
    <div style="position:fixed;bottom:22px;left:22px;z-index:9999;background:rgba(11,26,51,0.92);
                color:#FFFFFF;padding:10px 14px;border-radius:12px;border:1px solid rgba(255,255,255,0.2);
                box-shadow:0 6px 18px rgba(0,0,0,0.35);font-family:'Plus Jakarta Sans',sans-serif;font-size:12px;">
        <div style="font-weight:800;color:#FCD34D;margin-bottom:6px;">Intensitas Kejadian (Centroid Provinsi)</div>
        <div style="margin:2px 0;"><span style="display:inline-block;width:10px;height:10px;border-radius:50%;background:#E11D48;margin-right:6px;"></span>Ekstrem (&ge; 70% maks)</div>
        <div style="margin:2px 0;"><span style="display:inline-block;width:10px;height:10px;border-radius:50%;background:#F59E0B;margin-right:6px;"></span>Tinggi (40% – 69% maks)</div>
        <div style="margin:2px 0;"><span style="display:inline-block;width:10px;height:10px;border-radius:50%;background:#10B981;margin-right:6px;"></span>Sedang (&lt; 40% maks)</div>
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
