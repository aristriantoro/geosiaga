"""Exploratory Data Analysis, KPIs, Data Quality, and Automated Insights."""

import pandas as pd
import config
from utils.helpers import format_int


def compute_kpis(df: pd.DataFrame) -> dict[str, int]:
    """Compute core disaster KPIs dynamically from the active dataframe."""
    if df.empty:
        return {
            "total_events": 0,
            "total_types": 0,
            "total_provinces": 0,
            "total_deaths": 0,
            "total_missing": 0,
            "total_injured": 0,
            "total_displaced": 0,
            "total_damaged_houses": 0,
        }

    damaged_houses = (
        df["Rumah Rusak Berat"].sum()
        + df["Rumah Rusak Sedang"].sum()
        + df["Rumah Rusak Ringan"].sum()
        + df["Rumah Terendam"].sum()
    )

    return {
        "total_events": int(len(df)),
        "total_types": int(df[config.TARGET_COL].nunique()),
        "total_provinces": int(df["Provinsi"].nunique()),
        "total_deaths": int(df["Meninggal"].sum()),
        "total_missing": int(df["Hilang"].sum()),
        "total_injured": int(df["Luka / Sakit"].sum()),
        "total_displaced": int(df["menderita_mengungsi"].sum()),
        "total_damaged_houses": int(damaged_houses),
    }


def generate_disaster_insights(df: pd.DataFrame) -> list[dict[str, str]]:
    """Generate automated factual insights strictly from the active dataset."""
    if df.empty:
        return [
            {
                "level": "warn",
                "text": "Tidak ada data yang sesuai dengan kombinasi filter saat ini.",
            }
        ]

    insights: list[dict[str, str]] = []
    total = len(df)

    # 1. Dominant disaster type
    type_counts = df[config.TARGET_COL].value_counts()
    top_type = type_counts.index[0]
    top_type_n = int(type_counts.iloc[0])
    top_type_pct = (top_type_n / total) * 100
    insights.append(
        {
            "level": "info",
            "text": (
                f"<strong>Bencana Paling Dominan:</strong> <strong>{top_type}</strong> "
                f"mendominasi dengan <strong>{format_int(top_type_n)}</strong> kejadian "
                f"({top_type_pct:.1f}% dari total {format_int(total)} kejadian)."
            ),
        }
    )

    # 2. Category comparison (top 2 vs bottom)
    if len(type_counts) >= 2:
        second_type = type_counts.index[1]
        second_n = int(type_counts.iloc[1])
        combined_pct = ((top_type_n + second_n) / total) * 100
        least_type = type_counts.index[-1]
        least_n = int(type_counts.iloc[-1])
        insights.append(
            {
                "level": "info",
                "text": (
                    f"<strong>Konsentrasi Kategori:</strong> Gabungan <strong>{top_type}</strong> "
                    f"dan <strong>{second_type}</strong> ({format_int(second_n)} kejadian) "
                    f"mencakup <strong>{combined_pct:.1f}%</strong> seluruh kejadian, sementara "
                    f"<strong>{least_type}</strong> paling jarang ({format_int(least_n)} kejadian)."
                ),
            }
        )

    # 3. Highest province
    prov_counts = df["Provinsi"].value_counts()
    top_prov = prov_counts.index[0]
    top_prov_n = int(prov_counts.iloc[0])
    top_prov_pct = (top_prov_n / total) * 100
    insights.append(
        {
            "level": "warn",
            "text": (
                f"<strong>Provinsi Paling Rawan:</strong> <strong>{top_prov}</strong> mencatat "
                f"kejadian tertinggi sebanyak <strong>{format_int(top_prov_n)}</strong> kejadian "
                f"({top_prov_pct:.1f}% dari wilayah terpilih)."
            ),
        }
    )

    # 4. Peak year
    year_counts = df["Tahun"].value_counts()
    top_year = int(year_counts.index[0])
    top_year_n = int(year_counts.iloc[0])
    insights.append(
        {
            "level": "info",
            "text": (
                f"<strong>Tahun Puncak Kejadian:</strong> Tahun <strong>{top_year}</strong> "
                f"memiliki jumlah kejadian tertinggi sebanyak <strong>{format_int(top_year_n)}</strong> "
                f"kejadian."
            ),
        }
    )

    # 5. Human & infrastructure impact
    deaths = int(df["Meninggal"].sum())
    missing = int(df["Hilang"].sum())
    injured = int(df["Luka / Sakit"].sum())
    displaced = int(df["menderita_mengungsi"].sum())
    flooded = int(df["Rumah Terendam"].sum())
    insights.append(
        {
            "level": "danger",
            "text": (
                f"<strong>Dampak Kemanusiaan & Pemukiman:</strong> Tercatat "
                f"<strong>{format_int(deaths)}</strong> korban meninggal, "
                f"<strong>{format_int(missing)}</strong> hilang, "
                f"<strong>{format_int(injured)}</strong> luka/sakit, "
                f"<strong>{format_int(displaced)}</strong> jiwa menderita/mengungsi, serta "
                f"<strong>{format_int(flooded)}</strong> unit rumah terendam."
            ),
        }
    )

    return insights


def compute_data_quality(df: pd.DataFrame) -> dict:
    """Compute data quality metrics for the Data Exploration page."""
    n_rows, n_cols = df.shape
    total_cells = n_rows * n_cols
    missing_per_col = df.isnull().sum()
    total_missing = int(missing_per_col.sum())
    completeness_pct = ((total_cells - total_missing) / total_cells * 100) if total_cells else 0.0
    duplicate_rows = int(df.duplicated().sum())

    dtype_series = df.dtypes.astype(str).value_counts().reset_index()
    dtype_series.columns = ["Tipe Data", "Jumlah Kolom"]

    missing_df = pd.DataFrame(
        {
            "Kolom": missing_per_col.index,
            "Missing Values": missing_per_col.values,
            "Persentase Missing (%)": (missing_per_col.values / n_rows * 100) if n_rows else 0.0,
            "Tipe Data": df.dtypes.astype(str).values,
        }
    )

    return {
        "n_rows": n_rows,
        "n_cols": n_cols,
        "total_missing": total_missing,
        "completeness_pct": completeness_pct,
        "duplicate_rows": duplicate_rows,
        "missing_df": missing_df,
        "dtype_df": dtype_series,
    }
