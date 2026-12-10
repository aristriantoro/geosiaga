"""Page 4: Machine Learning Training, Evaluation, Confusion Matrix & Feature Importance."""

import pandas as pd
import streamlit as st

import config
from utils.data_loader import get_dataset
from utils.helpers import format_int, render_kpi_card, render_page_header
from utils.model_evaluator import (
    compute_feature_importance,
    evaluate_bundle,
    plot_confusion_matrix_heatmap,
    plot_feature_importance,
    plot_model_comparison,
)
from utils.model_trainer import (
    list_saved_bundles,
    load_model_bundle,
    save_model_bundle,
    train_models,
)
from utils.preprocessing import prepare_ml_data

df = get_dataset()

render_page_header(
    title="Machine Learning Classification Lab",
    subtitle="Pelatihan, evaluasi, dan perbandingan Decision Tree, Random Forest, serta Gaussian Naive Bayes.",
    badge="Target Klasifikasi: Jenis Bencana (8 Kategori) | Stratified Split & Pipeline Tanpa Data Leakage",
)

# Experiment & Training Controls
st.subheader("1. Konfigurasi Eksperimen & Pelatihan Model")

exp_names = list(config.EXPERIMENTS.keys())
selected_exp = st.radio("Pilih Skenario Eksperimen", options=exp_names, horizontal=True)
exp_cfg = config.EXPERIMENTS[selected_exp]

if exp_cfg["uses_post_event"]:
    st.warning(
        "**Catatan Metodologis Eksperimen 2:** Eksperimen ini menambahkan variabel dampak korban dan "
        "kerusakan infrastruktur **pascakejadian** untuk menguji pengaruhnya terhadap klasifikasi. "
        "Eksperimen ini **bukan** model prediksi sebelum bencana terjadi."
    )
else:
    st.info(f"**Tujuan Eksperimen 1:** {exp_cfg['description']}")

c1, c2, c3 = st.columns([1, 1, 2])
with c1:
    test_ratio = st.slider("Proporsi Data Uji (Test Split)", min_value=0.10, max_value=0.40, value=0.20, step=0.05)
with c2:
    random_state = st.number_input("Random State", min_value=0, max_value=9999, value=42, step=1)
with c3:
    sel_algos = st.multiselect(
        "Pilih Algoritma untuk Dilatih",
        options=config.ALGORITHMS,
        default=config.ALGORITHMS,
    )

with st.expander("Lihat Detail Preprocessing & Distribusi Kelas Target", expanded=False):
    X_preview, y_preview, class_dist = prepare_ml_data(df, exp_cfg["features"])
    p_left, p_right = st.columns(2)
    with p_left:
        st.markdown("**Fitur Input yang Digunakan:**")
        st.write(", ".join(exp_cfg["features"]))
        st.markdown("**Kolom yang Dikecualikan (Anti-Leakage):**")
        st.write(", ".join(config.EXCLUDED_COLS))
    with p_right:
        st.markdown("**Distribusi Kelas Target (`Jenis Bencana`):**")
        st.dataframe(class_dist, use_container_width=True, height=260)

btn_col1, btn_col2, _ = st.columns([1.2, 1.2, 2])
with btn_col1:
    train_clicked = st.button("Latih Model Sekarang", type="primary", use_container_width=True)
with btn_col2:
    saved_bundles = list_saved_bundles()
    can_load = exp_cfg["key"] in saved_bundles
    load_clicked = st.button(
        "Muat Model Tersimpan",
        disabled=not can_load,
        use_container_width=True,
    )

if train_clicked:
    if not sel_algos:
        st.error("Pilih minimal satu algoritma untuk dilatih.")
        st.stop()
    with st.spinner("Melatih pipeline preprocessing dan model Machine Learning..."):
        bundle = train_models(
            df=df,
            experiment_name=selected_exp,
            test_size=test_ratio,
            random_state=int(random_state),
            selected_algorithms=sel_algos,
        )
        saved_path = save_model_bundle(bundle)
        eval_res = evaluate_bundle(bundle)
        st.session_state["ml_bundle"] = bundle
        st.session_state["ml_eval"] = eval_res
    st.success(f"Pelatihan selesai! Model disimpan ke `{saved_path.name}` dan siap digunakan pada halaman Prediction.")

elif load_clicked and can_load:
    loaded = load_model_bundle(str(saved_bundles[exp_cfg["key"]]))
    if loaded is not None:
        st.session_state["ml_bundle"] = loaded
        st.session_state["ml_eval"] = evaluate_bundle(loaded)
        st.success(f"Berhasil memuat model tersimpan untuk **{loaded['experiment_name']}**.")

# Display Evaluation Results
bundle = st.session_state.get("ml_bundle")
eval_res = st.session_state.get("ml_eval")

if not bundle or not eval_res:
    st.info("Klik **Latih Model Sekarang** (atau **Muat Model Tersimpan** jika tersedia) untuk melihat hasil evaluasi lengkap.")
    st.stop()

st.markdown("---")
st.subheader(f"2. Hasil Evaluasi — {bundle['experiment_name']}")

k1, k2, k3, k4 = st.columns(4)
with k1:
    render_kpi_card("Data Latih", format_int(bundle["train_size"]), f"{(1 - bundle['test_size']) * 100:.0f}% stratified", "navy")
with k2:
    render_kpi_card("Data Uji", format_int(bundle["test_size_rows"]), f"{bundle['test_size'] * 100:.0f}% stratified", "blue")
with k3:
    render_kpi_card("Jumlah Fitur", format_int(len(bundle["features"])), "Fitur input aktif", "orange")
with k4:
    comp_df: pd.DataFrame = eval_res["comparison_df"]
    best_metric_col = st.selectbox(
        "Metrik Penentu Model Terbaik",
        options=["Accuracy", "F1-Score (Weighted)", "F1-Score (Macro)"],
        index=0,
    )

best_row = comp_df.sort_values(best_metric_col, ascending=False).iloc[0]
best_algo = best_row["Algoritma"]

# 3 Model Summary Cards matching reference UI
m_cols = st.columns(len(comp_df))
for col, (_, row) in zip(m_cols, comp_df.iterrows()):
    algo = row["Algoritma"]
    is_best = algo == best_algo
    card_cls = "model-card best" if is_best else "model-card"
    if is_best:
        badge_html = '<span class="model-badge best">MODEL TERBAIK</span>'
    elif algo == "Decision Tree":
        badge_html = '<span class="model-badge tree">INTERPRETABLE</span>'
    else:
        badge_html = '<span class="model-badge nb">PROBABILISTIC</span>'

    with col:
        st.markdown(
            f"""
            <div class="{card_cls}">
                <div class="model-card-header">
                    <span class="model-card-title">{algo}</span>
                    {badge_html}
                </div>
                <div style="display:flex;gap:1.5rem;align-items:baseline;">
                    <div>
                        <div style="font-size:0.72rem;color:#64748B;">Accuracy</div>
                        <div class="model-metric-val">{row['Accuracy']:.2f}%</div>
                    </div>
                    <div>
                        <div style="font-size:0.72rem;color:#64748B;">Macro F1</div>
                        <div style="font-family:'JetBrains Mono',monospace;font-size:1.1rem;font-weight:700;color:#2563EB;">{row['F1-Score (Macro)']:.2f}%</div>
                    </div>
                    <div>
                        <div style="font-size:0.72rem;color:#64748B;">Weighted F1</div>
                        <div style="font-family:'JetBrains Mono',monospace;font-size:1.1rem;font-weight:700;color:#0F172A;">{row['F1-Score (Weighted)']:.2f}%</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)

# Model Comparison Table & Chart
st.markdown("### Perbandingan Performa Model")
st.dataframe(comp_df, use_container_width=True, hide_index=True)

avg_mode = st.radio("Tampilkan Grafik Perbandingan Berdasarkan:", ["Weighted", "Macro"], horizontal=True)
plot_model_comparison(comp_df, average_type=avg_mode)

# Confusion Matrix & Classification Report per Algorithm
st.markdown("### 3. Confusion Matrix & Classification Report")
algo_tabs = st.tabs(list(bundle["pipelines"].keys()))
for tab, algo_name in zip(algo_tabs, bundle["pipelines"].keys()):
    with tab:
        m_data = eval_res["per_model"][algo_name]
        cm_col, info_col = st.columns([2, 1])
        with cm_col:
            plot_confusion_matrix_heatmap(m_data["confusion_matrix"], eval_res["labels"], algo_name)
        with info_col:
            st.markdown(
                """
                <div class="surface-card">
                    <h4 style="margin-top:0;color:#0B1F3A;">Panduan Confusion Matrix</h4>
                    <ul style="padding-left:1.1rem;font-size:0.88rem;line-height:1.55;">
                        <li><strong>True Positive (TP):</strong> Diagonal utama — prediksi benar sesuai kelas aktual.</li>
                        <li><strong>False Positive (FP):</strong> Jumlah pada kolom kelas tersebut di luar diagonal — salah diprediksi sebagai kelas ini.</li>
                        <li><strong>False Negative (FN):</strong> Jumlah pada baris kelas tersebut di luar diagonal — kelas aktual gagal dikenali.</li>
                        <li><strong>True Negative (TN):</strong> Sel di luar baris dan kolom kelas target — benar bukan kelas target.</li>
                    </ul>
                </div>
                """,
                unsafe_allow_html=True,
            )
        st.markdown(f"**Classification Report — {algo_name}**")
        st.dataframe(m_data["report_df"].round(4), use_container_width=True, hide_index=True)

# Feature Importance / Contribution
st.markdown("### 4. Analisis Feature Importance & Kontribusi Fitur")
fi_tabs = st.tabs(list(bundle["pipelines"].keys()))
for tab, algo_name in zip(fi_tabs, bundle["pipelines"].keys()):
    with tab:
        imp_df = compute_feature_importance(bundle, algo_name)
        if algo_name in ("Decision Tree", "Random Forest"):
            title = f"Feature Importance ({algo_name})"
            st.caption("Skor dihitung dari akumulasi penurunan impurity (Gini) pada fitur asli.")
        else:
            title = "Permutation Importance pada Data Uji (Gaussian Naive Bayes)"
            st.caption(
                "Gaussian Naive Bayes tidak memiliki atribut tree feature_importances_. "
                "Kontribusi fitur diukur secara objektif menggunakan Permutation Importance pada data uji."
            )
        plot_feature_importance(imp_df, title)
        with st.expander("Lihat Tabel Skor Fitur"):
            st.dataframe(imp_df, use_container_width=True, hide_index=True)
