"""Page 5: Disaster Classification Prediction."""

import streamlit as st

import config
from utils.data_loader import get_dataset
from utils.helpers import render_page_header
from utils.model_trainer import list_saved_bundles, load_model_bundle
from utils.prediction import predict_disaster
from utils.visualization import _COMMON_TITLE_STYLE, _COMMON_TOOLTIP_STYLE, render_echart

df = get_dataset()

render_page_header(
    title="Disaster Classification & Prediction",
    subtitle="Klasifikasi jenis bencana alam berdasarkan pola historis menggunakan model Machine Learning terlatih.",
    badge="Pipeline Terintegrasi | Menggunakan Preprocessing Identik dengan Tahap Pelatihan",
)

# Resolve active or saved model bundle
bundle = st.session_state.get("ml_bundle")
saved = list_saved_bundles()

if saved:
    exp_options = {
        cfg["key"]: name
        for name, cfg in config.EXPERIMENTS.items()
        if cfg["key"] in saved
    }
    if bundle is None and exp_options:
        first_key = next(iter(exp_options))
        bundle = load_model_bundle(str(saved[first_key]))
        if bundle:
            st.session_state["ml_bundle"] = bundle

if bundle is None:
    st.warning(
        "**Model belum tersedia.** Silakan buka halaman **Machine Learning**, pilih skenario "
        "eksperimen, dan klik **Latih Model Sekarang** terlebih dahulu."
    )
    st.stop()

# Allow switching between saved experiment bundles if both exist
if len(saved) > 1:
    key_list = list(saved.keys())
    labels_map = {
        cfg["key"]: name for name, cfg in config.EXPERIMENTS.items()
    }
    current_idx = key_list.index(bundle["experiment_key"]) if bundle["experiment_key"] in key_list else 0
    chosen_key = st.selectbox(
        "Pilih Skenario Model Terlatih",
        options=key_list,
        index=current_idx,
        format_func=lambda k: labels_map.get(k, k),
    )
    if chosen_key != bundle["experiment_key"]:
        loaded = load_model_bundle(str(saved[chosen_key]))
        if loaded:
            bundle = loaded
            st.session_state["ml_bundle"] = bundle

st.info(f"**Model Aktif:** {bundle['experiment_name']} | **Algoritma Tersedia:** {', '.join(bundle['algorithms'])}")

# Model Selection
mode = st.radio(
    "Mode Klasifikasi",
    options=["Bandingkan Ketiga Model Sekaligus", "Pilih Satu Algoritma"],
    horizontal=True,
)
if mode == "Pilih Satu Algoritma":
    chosen_algo = st.selectbox("Pilih Algoritma", options=bundle["algorithms"])
    target_algos = [chosen_algo]
else:
    target_algos = bundle["algorithms"]

st.markdown("### Input Parameter Kejadian")

prov_kab_map = bundle.get("prov_kab_map") or (
    df.groupby("Provinsi")["Kabupaten"].unique().apply(lambda x: sorted(x.tolist())).to_dict()
)
prov_list = sorted(prov_kab_map.keys())

col1, col2 = st.columns(2)
with col1:
    sel_prov = st.selectbox("Provinsi", options=prov_list)
with col2:
    kab_options = prov_kab_map.get(sel_prov, [])
    sel_kab = st.selectbox("Kabupaten / Kota", options=kab_options)

c3, c4, c5 = st.columns(3)
with c3:
    sel_tahun = st.number_input("Tahun", min_value=2020, max_value=2030, value=2025, step=1)
with c4:
    sel_bulan = st.selectbox(
        "Bulan",
        options=list(range(1, 13)),
        format_func=lambda m: f"{m} — {config.MONTH_NAMES_ID[m]}",
    )
with c5:
    sel_minggu = st.number_input("Minggu ke-", min_value=1, max_value=53, value=15, step=1)

input_payload: dict = {
    "Provinsi": sel_prov,
    "Kabupaten": sel_kab,
    "Tahun": int(sel_tahun),
    "Bulan": int(sel_bulan),
    "Minggu": int(sel_minggu),
}

# Dynamic inputs for Experiment 2 (post-event impact features)
if bundle.get("uses_post_event"):
    st.markdown("#### Input Dampak Korban & Kerusakan Infrastruktur (Eksperimen 2)")
    st.caption("Variabel pascakejadian ini digunakan sesuai skenario Eksperimen 2.")
    v_cols = st.columns(4)
    for idx, col_name in enumerate(config.VICTIM_COLS):
        with v_cols[idx % 4]:
            input_payload[col_name] = st.number_input(col_name, min_value=0, value=0, step=1, key=f"pred_{col_name}")

    i_cols = st.columns(3)
    for idx, col_name in enumerate(config.INFRASTRUCTURE_COLS):
        with i_cols[idx % 3]:
            input_payload[col_name] = st.number_input(col_name, min_value=0, value=0, step=1, key=f"pred_{col_name}")

if st.button("Jalankan Klasifikasi", type="primary"):
    results = predict_disaster(bundle, input_payload, target_algos)
    if not results:
        st.error("Tidak ada hasil klasifikasi yang dihasilkan.")
    else:
        st.markdown("---")
        st.subheader("Hasil Klasifikasi")

        res_cols = st.columns(len(results))
        for col, res in zip(res_cols, results):
            with col:
                conf_txt = f"{res['confidence']:.2f}%" if res["confidence"] is not None else "-"
                st.markdown(
                    f"""
                    <div class="kpi-card kpi-accent-blue">
                        <div class="kpi-label">{res['algorithm']}</div>
                        <div class="kpi-value" style="font-size:1.35rem;">{res['prediction']}</div>
                        <div class="kpi-sub">Probabilitas Tertinggi: <strong>{conf_txt}</strong></div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        # Brief consensus explanation
        preds = [r["prediction"] for r in results]
        if len(results) > 1:
            if len(set(preds)) == 1:
                st.success(
                    f"Ketiga algoritma sepakat mengklasifikasikan kombinasi input sebagai **{preds[0]}**."
                )
            else:
                summary_str = ", ".join(f"**{r['algorithm']}** → {r['prediction']}" for r in results)
                st.info(f"Terdapat variasi hasil antaralgoritma: {summary_str}.")

        # Probability Breakdown Tabs
        prob_tabs = st.tabs([f"Probabilitas — {r['algorithm']}" for r in results])
        for tab, res in zip(prob_tabs, results):
            with tab:
                if res["probabilities"] is not None:
                    prob_sorted = res["probabilities"].sort_values("Probabilitas (%)", ascending=True)
                    options = {
                        "title": {**_COMMON_TITLE_STYLE, "text": f"Distribusi Probabilitas — {res['algorithm']}"},
                        "tooltip": {**_COMMON_TOOLTIP_STYLE, "trigger": "axis"},
                        "grid": {"left": "3%", "right": "12%", "top": 50, "bottom": 20, "containLabel": True},
                        "xAxis": {"type": "value", "max": 100, "axisLabel": {"formatter": "{value}%", "color": "#334155"}},
                        "yAxis": {"type": "category", "data": prob_sorted["Jenis Bencana"].tolist(), "axisLabel": {"color": "#172B4D"}},
                        "series": [
                            {
                                "name": "Probabilitas",
                                "type": "bar",
                                "data": [float(v) for v in prob_sorted["Probabilitas (%)"].tolist()],
                                "itemStyle": {"color": "#2563EB", "borderRadius": [0, 6, 6, 0]},
                                "label": {"show": True, "position": "right", "formatter": "{c}%", "color": "#0B1F3A"},
                            }
                        ],
                    }
                    render_echart(options, height=340, key=f"pred_prob_{res['algorithm']}")
                    st.dataframe(res["probabilities"], use_container_width=True, hide_index=True)

st.markdown("---")
st.warning(
    "**Disclaimer:** Hasil klasifikasi merupakan keluaran model Machine Learning berdasarkan pola "
    "pada data historis. Hasil ini bukan prediksi waktu kejadian bencana maupun sistem peringatan dini real-time."
)
