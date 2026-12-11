"""Central configuration for the GeoSiaga application."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_FILENAME = "Data bencana di pulau Sumatra 2020-2026.xlsx"
DATA_PATH = DATA_DIR / DATA_FILENAME
FALLBACK_DATA_PATH = BASE_DIR / DATA_FILENAME
DATA_SHEET = "Sheet1"

ASSETS_DIR = BASE_DIR / "assets"
STYLE_PATH = ASSETS_DIR / "style.css"
LOGO_PATH = ASSETS_DIR / "logo.png"
UTI_LOGO_PATH = ASSETS_DIR / "uti_logo.png"
HERO_IMAGE_PATH = ASSETS_DIR / "hero_sumatra.jpg"

MODELS_DIR = BASE_DIR / "models"
GEO_DATA_DIR = BASE_DIR / "geo_data"

APP_NAME = "GeoSiaga"
APP_TAGLINE = "Analyze. Predict. Prepare."
APP_SUBTITLE = "AI-Powered Natural Disaster Classification and Visualization Dashboard"
RESEARCH_TITLE = (
    "Analisis dan Visualisasi Klasifikasi Jenis Bencana Alam di Sumatra "
    "Menggunakan Decision Tree, Random Forest, dan Naive Bayes."
)

COURSE_NAME = "VISUALISASI DATA SI 24 DX"
GROUP_MEMBERS = [
    ("Ahmad Sultan Wira Negara", "24311063"),
    ("Aris Triantoro", "24311067"),
    ("Bunga Citra Lestari", "24311069"),
    ("Ririn Haryanti", "24311134"),
    ("Dhara Piolita", "24311096"),
]

HERO_BG_URL = "https://images.unsplash.com/photo-1451187580459-43490279c0fa?auto=format&fit=crop&w=1920&q=90"

# Color Palette (Disaster Intelligence Reference Theme)
COLORS = {
    "primary": "#0B1A33",
    "dark_navy": "#060F1E",
    "secondary_navy": "#102A56",
    "secondary": "#2563EB",
    "accent": "#F59E0B",
    "background": "#F1F5F9",
    "surface": "#FFFFFF",
    "text_primary": "#0F172A",
    "text_secondary": "#64748B",
    "danger": "#E11D48",
    "success": "#10B981",
    "indigo": "#4F46E5",
    "border": "#E2E8F0",
}

CHART_PALETTE = [
    "#2563EB",
    "#0F172A",
    "#F59E0B",
    "#10B981",
    "#E11D48",
    "#0284C7",
    "#8B5CF6",
    "#EC4899",
]

# Dataset Schema & ML Configuration
DATE_COL = "Tanggal / Waktu Kejadian"
TARGET_COL = "Jenis Bencana"
EXCLUDED_COLS = [
    "Unnamed: 0",
    "id",
    "Kode Jenis Kejadian",
    "Nama Kejadian",
    "Jenis Bencana",
]

CATEGORICAL_FEATURES = ["Provinsi", "Kabupaten"]
TEMPORAL_FEATURES = ["Tahun", "Bulan", "Minggu"]
EXP1_FEATURES = CATEGORICAL_FEATURES + TEMPORAL_FEATURES

VICTIM_COLS = ["Meninggal", "Hilang", "Luka / Sakit", "menderita_mengungsi"]
INFRASTRUCTURE_COLS = [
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
IMPACT_FEATURES = VICTIM_COLS + INFRASTRUCTURE_COLS
EXP2_FEATURES = EXP1_FEATURES + IMPACT_FEATURES

EXPERIMENTS = {
    "Eksperimen 1: Fitur Waktu & Wilayah": {
        "key": "exp1",
        "features": EXP1_FEATURES,
        "description": (
            "Mengklasifikasikan jenis bencana berdasarkan karakteristik waktu "
            "(Tahun, Bulan, Minggu) dan lokasi administratif (Provinsi, Kabupaten)."
        ),
        "uses_post_event": False,
    },
    "Eksperimen 2: Fitur Waktu, Wilayah & Dampak": {
        "key": "exp2",
        "features": EXP2_FEATURES,
        "description": (
            "Menambahkan variabel dampak korban dan kerusakan infrastruktur pascakejadian "
            "untuk mengevaluasi pengaruhnya terhadap performa klasifikasi."
        ),
        "uses_post_event": True,
    },
}

ALGORITHMS = ["Decision Tree", "Random Forest", "Naive Bayes"]

SUMATRA_PROVINCES = [
    "Aceh",
    "Sumatera Utara",
    "Sumatera Barat",
    "Riau",
    "Kepulauan Riau",
    "Jambi",
    "Sumatera Selatan",
    "Bengkulu",
    "Lampung",
    "Kepulauan Bangka Belitung",
]

# Administrative centroids for Sumatra provinces (used only as administrative markers,
# never claimed as exact disaster event coordinates).
PROVINCE_CENTROIDS = {
    "Aceh": (4.6951, 96.7494),
    "Sumatera Utara": (2.1154, 99.5451),
    "Sumatera Barat": (-0.7399, 100.8000),
    "Riau": (0.2933, 101.7068),
    "Kepulauan Riau": (3.9457, 108.1429),
    "Jambi": (-1.6101, 103.6131),
    "Sumatera Selatan": (-3.3194, 103.9144),
    "Bengkulu": (-3.7928, 102.2608),
    "Lampung": (-4.5586, 105.4068),
    "Kepulauan Bangka Belitung": (-2.7411, 106.4406),
}

MONTH_NAMES_ID = {
    1: "Januari",
    2: "Februari",
    3: "Maret",
    4: "April",
    5: "Mei",
    6: "Juni",
    7: "Juli",
    8: "Agustus",
    9: "September",
    10: "Oktober",
    11: "November",
    12: "Desember",
}

DISASTER_ICONS = {
    "Banjir": "🌊",
    "Kebakaran hutan dan lahan": "🔥",
    "Cuaca ekstrem": "⛈️",
    "Longsor": "⛰️",
    "Gelombang pasang / Abrasi": "🌊",
    "Gempabumi": "🌋",
    "Kekeringan": "☀️",
    "Erupsi gunung api": "🌋",
}
