"""Dataset loading, schema validation, and session state helpers."""

from pathlib import Path
from typing import Tuple
import pandas as pd
import streamlit as st

import config

REQUIRED_COLUMNS = [
    "Tanggal / Waktu Kejadian",
    "Minggu",
    "Bulan",
    "Tahun",
    "Provinsi",
    "Kabupaten",
    "Jenis Bencana",
    "Meninggal",
    "Hilang",
    "Luka / Sakit",
    "menderita_mengungsi",
    "Rumah Rusak Berat",
    "Rumah Rusak Sedang",
    "Rumah Rusak Ringan",
    "Rumah Terendam",
    "Satuan Pendidikan Rusak",
    "Rumah Ibadat Rusak",
    "Fasilitas Pelayanan Kesehatan Rusak",
    "Kantor Rusak",
    "Jembatan Rusak",
]


def resolve_dataset_path() -> Path:
    """Return the path to the Sumatra disaster Excel dataset."""
    if config.DATA_PATH.exists():
        return config.DATA_PATH
    if config.FALLBACK_DATA_PATH.exists():
        return config.FALLBACK_DATA_PATH
    raise FileNotFoundError(
        f"Dataset tidak ditemukan di '{config.DATA_PATH}' maupun '{config.FALLBACK_DATA_PATH}'."
    )


def validate_dataset(df: pd.DataFrame) -> Tuple[bool, list[str]]:
    """Validate that required columns exist and dataset is non-empty."""
    errors: list[str] = []
    if df is None or df.empty:
        errors.append("Dataset kosong atau gagal dibaca.")
        return False, errors

    missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing_cols:
        errors.append(f"Kolom wajib tidak ditemukan: {', '.join(missing_cols)}")

    return len(errors) == 0, errors


@st.cache_data(show_spinner="Memuat dataset bencana Sumatra...")
def load_disaster_data() -> pd.DataFrame:
    """Load, validate, and standardize types for the Sumatra disaster dataset."""
    path = resolve_dataset_path()
    df = pd.read_excel(path, sheet_name=config.DATA_SHEET, engine="openpyxl")

    is_valid, errors = validate_dataset(df)
    if not is_valid:
        raise ValueError(" | ".join(errors))

    # Parse datetime column safely
    df[config.DATE_COL] = pd.to_datetime(df[config.DATE_COL], errors="coerce")

    # Standardize string columns (strip surrounding whitespace)
    for col in ["Provinsi", "Kabupaten", "Jenis Bencana", "Nama Kejadian"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()

    # Ensure numeric types for temporal & impact columns
    numeric_cols = (
        config.TEMPORAL_FEATURES
        + config.IMPACT_FEATURES
        + [c for c in ["Jumlah Kejadian"] if c in df.columns]
    )
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)

    return df


def get_dataset() -> pd.DataFrame:
    """Get the cached dataset and store metadata in session_state."""
    try:
        df = load_disaster_data()
        st.session_state["dataset_loaded"] = True
        return df
    except Exception as exc:
        st.session_state["dataset_loaded"] = False
        st.error(f"Gagal memuat dataset: {exc}")
        st.stop()


def get_period_string(df: pd.DataFrame) -> str:
    """Return formatted min-max date range string from the active dataset."""
    if df.empty or config.DATE_COL not in df.columns:
        return "-"
    valid_dates = df[config.DATE_COL].dropna()
    if valid_dates.empty:
        return "-"
    min_d = valid_dates.min().strftime("%d %b %Y")
    max_d = valid_dates.max().strftime("%d %b %Y")
    return f"{min_d} – {max_d}"
