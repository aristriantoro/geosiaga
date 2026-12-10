"""GeoSiaga — Main Streamlit Application Entry Point."""

from pathlib import Path
import streamlit as st

import config
from utils.data_loader import get_dataset, get_period_string
from utils.helpers import inject_custom_css, render_footer

st.set_page_config(
    page_title=f"{config.APP_NAME} — {config.APP_TAGLINE}",
    page_icon=str(config.LOGO_PATH) if Path(config.LOGO_PATH).exists() else None,
    layout="wide",
    initial_sidebar_state="collapsed",
)

inject_custom_css()
if Path(config.LOGO_PATH).exists():
    st.logo(str(config.LOGO_PATH))

# Preload & validate dataset into cache once at app startup
df = get_dataset()
period_str = get_period_string(df)

pages = [
    st.Page("pages/1_Overview.py", title="Overview", icon=":material/dashboard:", default=True),
    st.Page("pages/2_Data_Exploration.py", title="Data Exploration", icon=":material/table_view:"),
    st.Page("pages/3_Data_Visualization.py", title="Data Visualization", icon=":material/bar_chart:"),
    st.Page("pages/4_Machine_Learning.py", title="Machine Learning", icon=":material/model_training:"),
    st.Page("pages/5_Prediction.py", title="Live Prediction", icon=":material/online_prediction:"),
    st.Page("pages/6_Geospatial_Map.py", title="Peta Bencana", icon=":material/map:"),
    st.Page("pages/7_AI_Chatbot.py", title="AI Chatbot", icon=":material/smart_toy:"),
    st.Page("pages/8_About.py", title="About", icon=":material/info:"),
]

pg = st.navigation(pages, position="top")
pg.run()
render_footer(period_str)
