"""Page 5: Live Prediction & Disaster Classification."""

import streamlit as st

import config
from utils.data_loader import get_dataset
from utils.helpers import render_page_header
from utils.model_trainer import list_saved_bundles, load_model_bundle
from utils.prediction import predict_disaster
from utils.visualization import _COMMON_TITLE_STYLE, _COMMON_TOOLTIP_STYLE, render_echart

df = get_dataset()

render_page_header(
    title="Live Disaster Classification",
    subtitle="Simulasi klasifikasi jenis bencana alam berdasarkan pola historis menggunakan model Machine Learning terlatih.",
    badge="Inference Engine",
    secondary_badge="Preprocessing Identik dengan Tahap Pelatihan",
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
    labels_map = {cfg["key"]: name for name, cfg in config.EXPERIMENTS.items()}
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

prov_kab_map = bundle.get("prov_kab_map") or (
    df.groupby("Provinsi")["Kabupaten"].unique().apply(lambda x: sorted(x.tolist())).to_dict()
)
prov_list = sorted(prov_kab_map.keys())

left_col, right_col = st.columns([5, 7], gap="large")

with left_col:
    st.markdown(
        f"""
        <div class="surface-card" style="padding:1rem 1.25rem;margin-bottom:0.8rem;">
            <span style="font-family:'JetBrains Mono',monospace;font-size:0.7rem;font-weight:700;color:#2563EB;background:#EFF6FF;padding:0.2rem 0.55rem;border-radius:6px;">INFERENCE ENGINE</span>
            <h3 style="margin:0.45rem 0 0.2rem 0;font-size:1.05rem;">Parameter Klasifikasi</h3>
            <p style="font-size:0.78rem;color:#64748B;margin:0;">Model Aktif: <strong>{bundle['experiment_name']}</strong></p>
        </div>
        """,
        unsafe_allow_html=True,
    )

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

    sel_prov = st.selectbox("Provinsi di Sumatra", options=prov_list)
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

    if bundle.get("uses_post_event"):
        with st.expander("Input Dampak Korban & Infrastruktur (Eksperimen 2)", expanded=True):
            v_cols = st.columns(2)
            for idx, col_name in enumerate(config.VICTIM_COLS):
                with v_cols[idx % 2]:
                    input_payload[col_name] = st.number_input(col_name, min_value=0, value=0, step=1, key=f"pred_{col_name}")

            i_cols = st.columns(2)
            for idx, col_name in enumerate(config.INFRASTRUCTURE_COLS):
                with i_cols[idx % 2]:
                    input_payload[col_name] = st.number_input(col_name, min_value=0, value=0, step=1, key=f"pred_{col_name}")

    run_pred = st.button("Jalankan Klasifikasi Bencana Sekarang", type="primary", use_container_width=True)

with right_col:
    if run_pred:
        results = predict_disaster(bundle, input_payload, target_algos)
        st.session_state["last_prediction_results"] = results
        st.session_state["last_prediction_meta"] = (
            f"{sel_kab}, {sel_prov} • {config.MONTH_NAMES_ID[sel_bulan]} {sel_tahun} (Minggu ke-{sel_minggu})"
        )

    results = st.session_state.get("last_prediction_results")
    meta_str = st.session_state.get("last_prediction_meta", "")

    if not results:
        st.markdown(
            """
            <div class="surface-card" style="text-align:center;padding:3rem 1.5rem;">
                <h3 style="margin-top:0;color:#0B1A33;">Siap Melakukan Klasifikasi</h3>
                <p style="color:#64748B;font-size:0.9rem;">
                    Atur parameter wilayah dan waktu di sebelah kiri, lalu klik
                    <strong>Jalankan Klasifikasi Bencana Sekarang</strong> untuk melihat hasil model dan distribusi probabilitasnya.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        primary_res = results[0]
        conf_str = f"{primary_res['confidence']:.1f}%" if primary_res["confidence"] is not None else "-"
        st.markdown(
            f"""
            <div class="pred-result-hero">
                <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:0.5rem;">
                    <span class="pred-result-kicker">Hasil Klasifikasi ({primary_res['algorithm']})</span>
                    <span style="background:rgba(16,185,129,0.22);border:1px solid rgba(16,185,129,0.5);padding:0.2rem 0.65rem;border-radius:999px;font-family:'JetBrains Mono',monospace;font-size:0.75rem;font-weight:700;">Confidence: {conf_str}</span>
                </div>
                <div class="pred-result-title">{primary_res['prediction']}</div>
                <div style="font-size:0.82rem;color:#CBD5E1;">Wilayah: {meta_str}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if len(results) > 1:
            res_cols = st.columns(len(results))
            for col, res in zip(res_cols, results):
                with col:
                    c_txt = f"{res['confidence']:.2f}%" if res["confidence"] is not None else "-"
                    st.markdown(
                        f"""
                        <div class="kpi-card kpi-accent-blue" style="padding:0.8rem 0.95rem;">
                            <div class="kpi-label">{res['algorithm']}</div>
                            <div class="kpi-value" style="font-size:1.1rem;">{res['prediction']}</div>
                            <div class="kpi-sub">Probabilitas: <strong>{c_txt}</strong></div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
            st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)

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
                        "yAxis": {"type": "category", "data": prob_sorted["Jenis Bencana"].tolist(), "axisLabel": {"color": "#0F172A"}},
                        "series": [
                            {
                                "name": "Probabilitas",
                                "type": "bar",
                                "data": [float(v) for v in prob_sorted["Probabilitas (%)"].tolist()],
                                "itemStyle": {"color": "#2563EB", "borderRadius": [0, 6, 6, 0]},
                                "label": {"show": True, "position": "right", "formatter": "{c}%", "color": "#0B1A33"},
                            }
                        ],
                    }
                    render_echart(options, height=320, key=f"pred_prob_{res['algorithm']}")
                    st.dataframe(res["probabilities"], use_container_width=True, hide_index=True)

    st.warning(
        "**Disclaimer:** Hasil klasifikasi merupakan keluaran model Machine Learning berdasarkan pola "
        "pada data historis. Hasil ini bukan prediksi waktu kejadian bencana maupun sistem peringatan dini real-time."
    )
