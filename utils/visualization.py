"""Interactive Apache ECharts visualizations for GeoSiaga."""

from typing import Any
import pandas as pd
from streamlit_echarts import st_echarts

import config

ECHARTS_PALETTE = [
    "#2563EB",
    "#0B1F3A",
    "#F59E0B",
    "#16A34A",
    "#DC2626",
    "#0891B2",
    "#7C3AED",
    "#DB2777",
]

_COMMON_TITLE_STYLE = {
    "textStyle": {
        "color": "#0B1F3A",
        "fontSize": 15,
        "fontWeight": 700,
        "fontFamily": "Inter, sans-serif",
    },
    "left": 10,
    "top": 8,
}

_COMMON_TOOLTIP_STYLE = {
    "backgroundColor": "#0B1F3A",
    "borderColor": "#2563EB",
    "borderWidth": 1,
    "textStyle": {"color": "#FFFFFF", "fontSize": 12},
}

_COMMON_TOOLBOX = {
    "right": 14,
    "top": 6,
    "feature": {
        "saveAsImage": {"title": "Unduh PNG", "pixelRatio": 2},
    },
}


def render_echart(options: dict[str, Any], height: int = 400, key: str | None = None) -> None:
    """Render an Apache ECharts figure inside a styled white card container."""
    options.setdefault("animationDuration", 750)
    options.setdefault("animationEasing", "cubicOut")
    st_echarts(options=options, height=f"{height}px", width="100%", key=key)


def chart_disaster_type_hbar(df: pd.DataFrame, height: int = 410, key: str | None = None) -> None:
    """Horizontal Bar Chart: Distribusi jenis bencana."""
    counts = df[config.TARGET_COL].value_counts().sort_values(ascending=True)
    categories = counts.index.tolist()
    values = [int(v) for v in counts.values]
    data_items = [
        {"value": val, "itemStyle": {"color": ECHARTS_PALETTE[i % len(ECHARTS_PALETTE)], "borderRadius": [0, 6, 6, 0]}}
        for i, val in enumerate(reversed(values))
    ]
    data_items.reverse()

    options = {
        "title": {**_COMMON_TITLE_STYLE, "text": "Distribusi Jenis Bencana di Sumatra"},
        "tooltip": {**_COMMON_TOOLTIP_STYLE, "trigger": "axis", "axisPointer": {"type": "shadow"}},
        "toolbox": _COMMON_TOOLBOX,
        "grid": {"left": "3%", "right": "12%", "top": 52, "bottom": 20, "containLabel": True},
        "xAxis": {
            "type": "value",
            "axisLabel": {"color": "#334155"},
            "splitLine": {"lineStyle": {"color": "#E2E8F0"}},
        },
        "yAxis": {
            "type": "category",
            "data": categories,
            "axisLabel": {"color": "#172B4D", "fontWeight": 500},
            "axisLine": {"lineStyle": {"color": "#CBD5E1"}},
        },
        "series": [
            {
                "name": "Jumlah Kejadian",
                "type": "bar",
                "data": data_items,
                "barMaxWidth": 28,
                "label": {
                    "show": True,
                    "position": "right",
                    "color": "#0B1F3A",
                    "fontWeight": 600,
                },
            }
        ],
    }
    render_echart(options, height=height, key=key)


def chart_disaster_type_donut(df: pd.DataFrame, height: int = 410, key: str | None = None) -> None:
    """Donut Chart: Proporsi jenis bencana dalam persentase."""
    counts = df[config.TARGET_COL].value_counts()
    pie_data = [
        {
            "name": str(name),
            "value": int(val),
            "itemStyle": {"color": ECHARTS_PALETTE[idx % len(ECHARTS_PALETTE)]},
        }
        for idx, (name, val) in enumerate(counts.items())
    ]

    options = {
        "title": {**_COMMON_TITLE_STYLE, "text": "Proporsi Jenis Bencana (%)"},
        "tooltip": {
            **_COMMON_TOOLTIP_STYLE,
            "trigger": "item",
            "formatter": "{b}<br/>Kejadian: <b>{c}</b> ({d}%)",
        },
        "toolbox": _COMMON_TOOLBOX,
        "legend": {
            "orient": "horizontal",
            "bottom": 14,
            "textStyle": {"color": "#172B4D", "fontSize": 11},
            "type": "scroll",
        },
        "series": [
            {
                "name": "Jenis Bencana",
                "type": "pie",
                "radius": ["44%", "72%"],
                "center": ["50%", "47%"],
                "avoidLabelOverlap": True,
                "itemStyle": {"borderRadius": 6, "borderColor": "#FFFFFF", "borderWidth": 2},
                "label": {"show": True, "formatter": "{b}: {d}%", "color": "#172B4D", "fontSize": 11},
                "emphasis": {
                    "label": {"show": True, "fontSize": 13, "fontWeight": "bold"},
                    "scaleSize": 8,
                },
                "data": pie_data,
            }
        ],
    }
    render_echart(options, height=height, key=key)


def chart_yearly_trend_line(
    df: pd.DataFrame,
    area: bool = False,
    height: int = 400,
    key: str | None = None,
) -> None:
    """Line / Area Chart: Tren kejadian bencana berdasarkan tahun."""
    yearly = df.groupby("Tahun").size().sort_index()
    years = [str(y) for y in yearly.index.tolist()]
    vals = [int(v) for v in yearly.values.tolist()]

    series_cfg: dict[str, Any] = {
        "name": "Jumlah Kejadian",
        "type": "line",
        "smooth": True,
        "symbol": "circle",
        "symbolSize": 9,
        "data": vals,
        "lineStyle": {"width": 3, "color": "#2563EB"},
        "itemStyle": {"color": "#0B1F3A", "borderColor": "#2563EB", "borderWidth": 2},
        "label": {"show": True, "position": "top", "color": "#0B1F3A", "fontWeight": 600},
    }
    if area:
        series_cfg["areaStyle"] = {
            "color": {
                "type": "linear",
                "x": 0,
                "y": 0,
                "x2": 0,
                "y2": 1,
                "colorStops": [
                    {"offset": 0, "color": "rgba(37, 99, 235, 0.35)"},
                    {"offset": 1, "color": "rgba(37, 99, 235, 0.03)"},
                ],
            }
        }

    title = "Akumulasi Tren Bencana per Tahun (Area)" if area else "Tren Kejadian Bencana per Tahun"
    options = {
        "title": {**_COMMON_TITLE_STYLE, "text": title},
        "tooltip": {**_COMMON_TOOLTIP_STYLE, "trigger": "axis"},
        "toolbox": _COMMON_TOOLBOX,
        "grid": {"left": "4%", "right": "5%", "top": 56, "bottom": 24, "containLabel": True},
        "xAxis": {
            "type": "category",
            "data": years,
            "axisLabel": {"color": "#172B4D", "fontWeight": 500},
            "axisLine": {"lineStyle": {"color": "#CBD5E1"}},
        },
        "yAxis": {
            "type": "value",
            "axisLabel": {"color": "#334155"},
            "splitLine": {"lineStyle": {"color": "#E2E8F0"}},
        },
        "series": [series_cfg],
    }
    render_echart(options, height=height, key=key)


def chart_monthly_trend_area(df: pd.DataFrame, height: int = 400, key: str | None = None) -> None:
    """Area Line Chart: Pola kejadian bencana berdasarkan bulan."""
    monthly = df.groupby("Bulan").size().sort_index()
    months = [config.MONTH_NAMES_ID.get(int(m), str(m)) for m in monthly.index.tolist()]
    vals = [int(v) for v in monthly.values.tolist()]

    options = {
        "title": {**_COMMON_TITLE_STYLE, "text": "Pola Kejadian Bencana Berdasarkan Bulan"},
        "tooltip": {**_COMMON_TOOLTIP_STYLE, "trigger": "axis"},
        "toolbox": _COMMON_TOOLBOX,
        "grid": {"left": "4%", "right": "5%", "top": 56, "bottom": 30, "containLabel": True},
        "xAxis": {
            "type": "category",
            "data": months,
            "axisLabel": {"color": "#172B4D", "rotate": 25},
            "axisLine": {"lineStyle": {"color": "#CBD5E1"}},
        },
        "yAxis": {
            "type": "value",
            "axisLabel": {"color": "#334155"},
            "splitLine": {"lineStyle": {"color": "#E2E8F0"}},
        },
        "series": [
            {
                "name": "Jumlah Kejadian",
                "type": "line",
                "smooth": True,
                "symbolSize": 8,
                "data": vals,
                "lineStyle": {"width": 3, "color": "#F59E0B"},
                "itemStyle": {"color": "#F59E0B"},
                "areaStyle": {
                    "color": {
                        "type": "linear",
                        "x": 0,
                        "y": 0,
                        "x2": 0,
                        "y2": 1,
                        "colorStops": [
                            {"offset": 0, "color": "rgba(245, 158, 11, 0.35)"},
                            {"offset": 1, "color": "rgba(245, 158, 11, 0.03)"},
                        ],
                    }
                },
            }
        ],
    }
    render_echart(options, height=height, key=key)


def chart_province_hbar(df: pd.DataFrame, height: int = 420, key: str | None = None) -> None:
    """Horizontal Bar Chart: Jumlah kejadian bencana per provinsi."""
    prov = df["Provinsi"].value_counts().sort_values(ascending=True)
    options = {
        "title": {**_COMMON_TITLE_STYLE, "text": "Jumlah Kejadian Bencana per Provinsi"},
        "tooltip": {**_COMMON_TOOLTIP_STYLE, "trigger": "axis", "axisPointer": {"type": "shadow"}},
        "toolbox": _COMMON_TOOLBOX,
        "grid": {"left": "3%", "right": "12%", "top": 52, "bottom": 20, "containLabel": True},
        "xAxis": {
            "type": "value",
            "axisLabel": {"color": "#334155"},
            "splitLine": {"lineStyle": {"color": "#E2E8F0"}},
        },
        "yAxis": {
            "type": "category",
            "data": prov.index.tolist(),
            "axisLabel": {"color": "#172B4D", "fontWeight": 500},
            "axisLine": {"lineStyle": {"color": "#CBD5E1"}},
        },
        "series": [
            {
                "name": "Jumlah Kejadian",
                "type": "bar",
                "data": [int(v) for v in prov.values],
                "barMaxWidth": 24,
                "itemStyle": {
                    "borderRadius": [0, 6, 6, 0],
                    "color": {
                        "type": "linear",
                        "x": 0,
                        "y": 0,
                        "x2": 1,
                        "y2": 0,
                        "colorStops": [
                            {"offset": 0, "color": "#2563EB"},
                            {"offset": 1, "color": "#0B1F3A"},
                        ],
                    },
                },
                "label": {"show": True, "position": "right", "color": "#0B1F3A", "fontWeight": 600},
            }
        ],
    }
    render_echart(options, height=height, key=key)


def chart_top_regencies_hbar(
    df: pd.DataFrame,
    top_n: int = 10,
    height: int = 420,
    key: str | None = None,
) -> None:
    """Horizontal Bar Chart: Top N Kabupaten/Kota dengan kejadian terbanyak."""
    kab = (
        df.groupby(["Kabupaten", "Provinsi"])
        .size()
        .reset_index(name="Jumlah Kejadian")
        .sort_values("Jumlah Kejadian", ascending=False)
        .head(top_n)
        .sort_values("Jumlah Kejadian", ascending=True)
    )
    labels = (kab["Kabupaten"] + " (" + kab["Provinsi"] + ")").tolist()
    vals = [int(v) for v in kab["Jumlah Kejadian"].tolist()]

    options = {
        "title": {**_COMMON_TITLE_STYLE, "text": f"Top {top_n} Kabupaten/Kota dengan Kejadian Terbanyak"},
        "tooltip": {**_COMMON_TOOLTIP_STYLE, "trigger": "axis", "axisPointer": {"type": "shadow"}},
        "toolbox": _COMMON_TOOLBOX,
        "grid": {"left": "3%", "right": "12%", "top": 52, "bottom": 20, "containLabel": True},
        "xAxis": {
            "type": "value",
            "axisLabel": {"color": "#334155"},
            "splitLine": {"lineStyle": {"color": "#E2E8F0"}},
        },
        "yAxis": {
            "type": "category",
            "data": labels,
            "axisLabel": {"color": "#172B4D", "fontSize": 11},
            "axisLine": {"lineStyle": {"color": "#CBD5E1"}},
        },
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
    render_echart(options, height=height, key=key)


def chart_month_disaster_heatmap(df: pd.DataFrame, height: int = 450, key: str | None = None) -> None:
    """Heatmap: Hubungan bulan dengan jenis bencana."""
    pivot = df.pivot_table(
        index=config.TARGET_COL,
        columns="Bulan",
        values="Tahun",
        aggfunc="count",
        fill_value=0,
    )
    months_sorted = sorted(pivot.columns.tolist())
    month_labels = [config.MONTH_NAMES_ID.get(int(m), str(m)) for m in months_sorted]
    disaster_labels = pivot.index.tolist()

    heat_data = []
    max_val = 1
    for y_idx, d_name in enumerate(disaster_labels):
        for x_idx, m_num in enumerate(months_sorted):
            val = int(pivot.loc[d_name, m_num])
            max_val = max(max_val, val)
            heat_data.append([x_idx, y_idx, val])

    options = {
        "title": {**_COMMON_TITLE_STYLE, "text": "Heatmap Hubungan Bulan dan Jenis Bencana"},
        "tooltip": {
            **_COMMON_TOOLTIP_STYLE,
            "position": "top",
        },
        "toolbox": _COMMON_TOOLBOX,
        "grid": {"left": "3%", "right": "10%", "top": 52, "bottom": 76, "containLabel": True},
        "xAxis": {
            "type": "category",
            "data": month_labels,
            "splitArea": {"show": True},
            "axisLabel": {"color": "#172B4D", "rotate": 25},
        },
        "yAxis": {
            "type": "category",
            "data": disaster_labels,
            "splitArea": {"show": True},
            "axisLabel": {"color": "#172B4D", "fontSize": 11},
        },
        "visualMap": {
            "min": 0,
            "max": max_val,
            "calculable": True,
            "orient": "horizontal",
            "left": "center",
            "bottom": 14,
            "inRange": {"color": ["#EFF6FF", "#93C5FD", "#2563EB", "#0B1F3A"]},
            "textStyle": {"color": "#172B4D"},
        },
        "series": [
            {
                "name": "Jumlah Kejadian",
                "type": "heatmap",
                "data": heat_data,
                "label": {"show": True, "fontSize": 10},
                "emphasis": {
                    "itemStyle": {"shadowBlur": 10, "shadowColor": "rgba(11, 31, 58, 0.4)"}
                },
            }
        ],
    }
    render_echart(options, height=height, key=key)


def chart_impact_treemap(df: pd.DataFrame, height: int = 440, key: str | None = None) -> None:
    """Treemap: Perbandingan dampak bencana berdasarkan kategori bencana & komponen kerusakan."""
    import math
    from utils.helpers import format_int

    tree_nodes = []
    for idx, (d_type, grp) in enumerate(df.groupby(config.TARGET_COL)):
        rumah_rusak = int(
            grp["Rumah Rusak Berat"].sum()
            + grp["Rumah Rusak Sedang"].sum()
            + grp["Rumah Rusak Ringan"].sum()
        )
        rumah_terendam = int(grp["Rumah Terendam"].sum())
        fasilitas_total = int(
            grp["Satuan Pendidikan Rusak"].sum()
            + grp["Rumah Ibadat Rusak"].sum()
            + grp["Fasilitas Pelayanan Kesehatan Rusak"].sum()
            + grp["Kantor Rusak"].sum()
            + grp["Jembatan Rusak"].sum()
        )
        korban_total = int(
            grp["Meninggal"].sum() + grp["Hilang"].sum() + grp["Luka / Sakit"].sum()
        )
        mengungsi_total = int(grp["menderita_mengungsi"].sum())

        actual_total = rumah_rusak + rumah_terendam + fasilitas_total + korban_total
        # Use power-scaled visual area so smaller-impact disasters remain clearly readable,
        # while displaying exact actual counts on every tile & tooltip.
        visual_val = round(math.pow(max(actual_total, len(grp)), 0.32), 2)

        children = []
        for c_label, c_val in [
            ("Rumah Rusak (Berat/Sedang/Ringan)", rumah_rusak),
            ("Rumah Terendam", rumah_terendam),
            ("Fasilitas Umum Rusak", fasilitas_total),
            ("Korban (Meninggal/Hilang/Luka)", korban_total),
            ("Menderita / Mengungsi", mengungsi_total),
        ]:
            if c_val > 0:
                children.append(
                    {
                        "name": f"{c_label}\n{format_int(c_val)}",
                        "value": round(math.pow(c_val, 0.32), 2),
                    }
                )

        if not children:
            children.append({"name": f"Jumlah Kejadian\n{format_int(len(grp))}", "value": visual_val})

        tree_nodes.append(
            {
                "name": f"{d_type}\n({format_int(actual_total)} dampak)",
                "value": visual_val,
                "itemStyle": {
                    "color": ECHARTS_PALETTE[idx % len(ECHARTS_PALETTE)],
                    "borderRadius": 8,
                },
                "children": children,
            }
        )

    options = {
        "title": {
            **_COMMON_TITLE_STYLE,
            "text": "Treemap Perbandingan Dampak Bencana (Klik untuk Detail)",
        },
        "tooltip": {**_COMMON_TOOLTIP_STYLE, "trigger": "item", "formatter": "{b}"},
        "toolbox": _COMMON_TOOLBOX,
        "series": [
            {
                "name": "Dampak Bencana",
                "type": "treemap",
                "top": 52,
                "left": 10,
                "right": 10,
                "bottom": 46,
                "leafDepth": 1,
                "roam": False,
                "nodeClick": "zoomToNode",
                "breadcrumb": {
                    "show": True,
                    "left": "center",
                    "bottom": 12,
                    "height": 24,
                    "itemStyle": {"color": "#0B1F3A", "textStyle": {"color": "#FFFFFF", "fontSize": 11}},
                },
                "label": {
                    "show": True,
                    "formatter": "{b}",
                    "fontSize": 12,
                    "fontWeight": 600,
                    "color": "#FFFFFF",
                    "lineHeight": 17,
                },
                "levels": [
                    {
                        "itemStyle": {
                            "borderColor": "#FFFFFF",
                            "borderWidth": 3,
                            "gapWidth": 4,
                            "borderRadius": 8,
                        }
                    },
                    {
                        "colorSaturation": [0.45, 0.85],
                        "itemStyle": {
                            "borderColor": "#FFFFFF",
                            "borderWidth": 2,
                            "gapWidth": 3,
                            "borderRadius": 6,
                        },
                    },
                ],
                "data": tree_nodes,
            }
        ],
    }
    render_echart(options, height=height, key=key)


def chart_event_victim_scatter(df: pd.DataFrame, height: int = 440, key: str | None = None) -> None:
    """Scatter Plot: Hubungan jumlah kejadian bencana dengan jumlah korban per provinsi & jenis bencana."""
    agg = (
        df.groupby(["Provinsi", config.TARGET_COL])
        .agg(
            Kejadian=(config.TARGET_COL, "count"),
            Korban_Jiwa=("Meninggal", "sum"),
            Hilang=("Hilang", "sum"),
            Luka=("Luka / Sakit", "sum"),
            Mengungsi=("menderita_mengungsi", "sum"),
        )
        .reset_index()
    )
    agg["Total_Korban_Kritis"] = agg["Korban_Jiwa"] + agg["Hilang"] + agg["Luka"]

    series_list = []
    for idx, d_type in enumerate(sorted(agg[config.TARGET_COL].unique().tolist())):
        sub = agg[agg[config.TARGET_COL] == d_type]
        points = [
            {
                "value": [int(r["Kejadian"]), int(r["Total_Korban_Kritis"])],
                "provinsi": r["Provinsi"],
                "mengungsi": int(r["Mengungsi"]),
                "meninggal": int(r["Korban_Jiwa"]),
            }
            for _, r in sub.iterrows()
        ]
        series_list.append(
            {
                "name": str(d_type),
                "type": "scatter",
                "symbolSize": 14,
                "itemStyle": {
                    "color": ECHARTS_PALETTE[idx % len(ECHARTS_PALETTE)],
                    "opacity": 0.85,
                },
                "data": points,
            }
        )

    options = {
        "title": {**_COMMON_TITLE_STYLE, "text": "Korelasi Jumlah Kejadian vs Korban Jiwa"},
        "tooltip": {
            **_COMMON_TOOLTIP_STYLE,
            "trigger": "item",
        },
        "toolbox": _COMMON_TOOLBOX,
        "legend": {
            "bottom": 16,
            "left": "center",
            "type": "scroll",
            "textStyle": {"color": "#172B4D", "fontSize": 11},
        },
        "grid": {"left": "10%", "right": "6%", "top": 58, "bottom": 82, "containLabel": True},
        "xAxis": {
            "type": "value",
            "name": "Jumlah Kejadian",
            "nameLocation": "middle",
            "nameGap": 26,
            "nameTextStyle": {"color": "#0B1F3A", "fontWeight": 600},
            "axisLabel": {"color": "#334155"},
            "splitLine": {"lineStyle": {"color": "#E2E8F0"}},
        },
        "yAxis": {
            "type": "value",
            "name": "Korban Jiwa",
            "nameLocation": "middle",
            "nameGap": 48,
            "nameTextStyle": {"color": "#0B1F3A", "fontWeight": 600},
            "axisLabel": {"color": "#334155"},
            "splitLine": {"lineStyle": {"color": "#E2E8F0"}},
        },
        "series": series_list,
    }
    render_echart(options, height=height, key=key)


def chart_victim_impact_bar(df: pd.DataFrame, height: int = 400, key: str | None = None) -> None:
    """Bar Chart: Perbandingan dampak korban jiwa."""
    cats = ["Meninggal", "Hilang", "Luka / Sakit", "Menderita / Mengungsi"]
    vals = [
        int(df["Meninggal"].sum()),
        int(df["Hilang"].sum()),
        int(df["Luka / Sakit"].sum()),
        int(df["menderita_mengungsi"].sum()),
    ]
    bar_colors = ["#DC2626", "#F59E0B", "#2563EB", "#0B1F3A"]
    data_items = [
        {"value": v, "itemStyle": {"color": bar_colors[i], "borderRadius": [6, 6, 0, 0]}}
        for i, v in enumerate(vals)
    ]

    options = {
        "title": {**_COMMON_TITLE_STYLE, "text": "Distribusi Dampak Korban Jiwa"},
        "tooltip": {**_COMMON_TOOLTIP_STYLE, "trigger": "axis", "axisPointer": {"type": "shadow"}},
        "toolbox": _COMMON_TOOLBOX,
        "grid": {"left": "4%", "right": "4%", "top": 56, "bottom": 24, "containLabel": True},
        "xAxis": {
            "type": "category",
            "data": cats,
            "axisLabel": {"color": "#172B4D", "fontWeight": 500},
            "axisLine": {"lineStyle": {"color": "#CBD5E1"}},
        },
        "yAxis": {
            "type": "value",
            "axisLabel": {"color": "#334155"},
            "splitLine": {"lineStyle": {"color": "#E2E8F0"}},
        },
        "series": [
            {
                "name": "Jumlah Jiwa",
                "type": "bar",
                "data": data_items,
                "barMaxWidth": 48,
                "label": {"show": True, "position": "top", "color": "#0B1F3A", "fontWeight": 600},
            }
        ],
    }
    render_echart(options, height=height, key=key)


def chart_infrastructure_damage_hbar(df: pd.DataFrame, height: int = 440, key: str | None = None) -> None:
    """Horizontal Bar Chart: Distribusi kerusakan infrastruktur & rumah."""
    sums = {col: int(df[col].sum()) for col in config.INFRASTRUCTURE_COLS}
    sorted_items = sorted(sums.items(), key=lambda x: x[1])
    labels = [k for k, _ in sorted_items]
    vals = [v for _, v in sorted_items]

    options = {
        "title": {**_COMMON_TITLE_STYLE, "text": "Distribusi Kerusakan Infrastruktur & Rumah"},
        "tooltip": {**_COMMON_TOOLTIP_STYLE, "trigger": "axis", "axisPointer": {"type": "shadow"}},
        "toolbox": _COMMON_TOOLBOX,
        "grid": {"left": "3%", "right": "14%", "top": 52, "bottom": 20, "containLabel": True},
        "xAxis": {
            "type": "value",
            "axisLabel": {"color": "#334155"},
            "splitLine": {"lineStyle": {"color": "#E2E8F0"}},
        },
        "yAxis": {
            "type": "category",
            "data": labels,
            "axisLabel": {"color": "#172B4D", "fontSize": 11},
            "axisLine": {"lineStyle": {"color": "#CBD5E1"}},
        },
        "series": [
            {
                "name": "Jumlah Unit",
                "type": "bar",
                "data": vals,
                "barMaxWidth": 22,
                "itemStyle": {"color": "#0B1F3A", "borderRadius": [0, 6, 6, 0]},
                "label": {"show": True, "position": "right", "color": "#0B1F3A", "fontWeight": 600},
            }
        ],
    }
    render_echart(options, height=height, key=key)


def chart_missing_values_hbar(missing_df: pd.DataFrame, height: int = 430, key: str | None = None) -> None:
    """ECharts Horizontal Bar: Missing values per column."""
    labels = missing_df["Kolom"].tolist()[::-1]
    vals = [int(v) for v in missing_df["Missing Values"].tolist()[::-1]]
    options = {
        "title": {**_COMMON_TITLE_STYLE, "text": "Jumlah Missing Values per Kolom"},
        "tooltip": {**_COMMON_TOOLTIP_STYLE, "trigger": "axis"},
        "grid": {"left": "3%", "right": "10%", "top": 50, "bottom": 20, "containLabel": True},
        "xAxis": {"type": "value", "minInterval": 1, "max": max(5, max(vals) + 1)},
        "yAxis": {"type": "category", "data": labels, "axisLabel": {"color": "#172B4D", "fontSize": 11}},
        "series": [
            {
                "name": "Missing Values",
                "type": "bar",
                "data": vals,
                "itemStyle": {"color": "#2563EB", "borderRadius": [0, 4, 4, 0]},
            }
        ],
    }
    render_echart(options, height=height, key=key)


def chart_dtype_donut(dtype_df: pd.DataFrame, height: int = 360, key: str | None = None) -> None:
    """ECharts Donut: Column data type distribution."""
    pie_data = [
        {
            "name": str(r["Tipe Data"]),
            "value": int(r["Jumlah Kolom"]),
            "itemStyle": {"color": ECHARTS_PALETTE[idx % len(ECHARTS_PALETTE)]},
        }
        for idx, (_, r) in enumerate(dtype_df.iterrows())
    ]
    options = {
        "title": {**_COMMON_TITLE_STYLE, "text": "Distribusi Tipe Data Kolom"},
        "tooltip": {**_COMMON_TOOLTIP_STYLE, "trigger": "item", "formatter": "{b}: <b>{c}</b> kolom ({d}%)"},
        "legend": {"bottom": 4, "textStyle": {"color": "#172B4D"}},
        "series": [
            {
                "type": "pie",
                "radius": ["45%", "72%"],
                "center": ["50%", "46%"],
                "itemStyle": {"borderRadius": 6, "borderColor": "#FFFFFF", "borderWidth": 2},
                "label": {"show": True, "formatter": "{b}: {c}", "color": "#172B4D"},
                "data": pie_data,
            }
        ],
    }
    render_echart(options, height=height, key=key)
