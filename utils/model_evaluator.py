"""Model evaluation, confusion matrix, feature importance, and comparison charts."""

from typing import Any
import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)

import config
from utils.visualization import _COMMON_TITLE_STYLE, _COMMON_TOOLBOX, _COMMON_TOOLTIP_STYLE, render_echart


def evaluate_bundle(bundle: dict[str, Any]) -> dict[str, Any]:
    """Evaluate all trained pipelines in a bundle on the shared X_test, y_test."""
    X_test = bundle["X_test"]
    y_test = bundle["y_test"]
    labels = bundle["classes"]

    metrics_rows: list[dict[str, Any]] = []
    per_model: dict[str, dict[str, Any]] = {}

    for algo, pipe in bundle["pipelines"].items():
        y_pred = pipe.predict(X_test)

        acc = accuracy_score(y_test, y_pred)
        prec_macro = precision_score(y_test, y_pred, average="macro", zero_division=0)
        rec_macro = recall_score(y_test, y_pred, average="macro", zero_division=0)
        f1_macro = f1_score(y_test, y_pred, average="macro", zero_division=0)

        prec_weighted = precision_score(y_test, y_pred, average="weighted", zero_division=0)
        rec_weighted = recall_score(y_test, y_pred, average="weighted", zero_division=0)
        f1_weighted = f1_score(y_test, y_pred, average="weighted", zero_division=0)

        metrics_rows.append(
            {
                "Algoritma": algo,
                "Accuracy": round(acc * 100, 2),
                "Precision (Weighted)": round(prec_weighted * 100, 2),
                "Recall (Weighted)": round(rec_weighted * 100, 2),
                "F1-Score (Weighted)": round(f1_weighted * 100, 2),
                "Precision (Macro)": round(prec_macro * 100, 2),
                "Recall (Macro)": round(rec_macro * 100, 2),
                "F1-Score (Macro)": round(f1_macro * 100, 2),
            }
        )

        cm = confusion_matrix(y_test, y_pred, labels=labels)
        report_dict = classification_report(
            y_test, y_pred, labels=labels, output_dict=True, zero_division=0
        )
        report_df = pd.DataFrame(report_dict).transpose().reset_index()
        report_df = report_df.rename(columns={"index": "Kategori / Rata-rata"})

        per_model[algo] = {
            "y_pred": y_pred,
            "accuracy": acc,
            "precision_weighted": prec_weighted,
            "recall_weighted": rec_weighted,
            "f1_weighted": f1_weighted,
            "precision_macro": prec_macro,
            "recall_macro": rec_macro,
            "f1_macro": f1_macro,
            "confusion_matrix": cm,
            "report_df": report_df,
        }

    comparison_df = pd.DataFrame(metrics_rows)
    return {
        "comparison_df": comparison_df,
        "per_model": per_model,
        "labels": labels,
    }


def _aggregate_feature_names(raw_names: list[str], orig_features: list[str]) -> list[str]:
    """Map transformed feature names (e.g. cat__Provinsi_Aceh) back to original feature."""
    mapped: list[str] = []
    for name in raw_names:
        clean = name.split("__", 1)[-1]
        matched = clean
        for orig in sorted(orig_features, key=len, reverse=True):
            if clean == orig or clean.startswith(f"{orig}_"):
                matched = orig
                break
        mapped.append(matched)
    return mapped


def compute_feature_importance(
    bundle: dict[str, Any],
    algo: str,
) -> pd.DataFrame:
    """
    Compute feature importance for Decision Tree & Random Forest,
    or permutation importance on X_test for Naive Bayes.
    """
    pipe = bundle["pipelines"][algo]
    orig_features = bundle["features"]

    if algo in ("Decision Tree", "Random Forest"):
        clf = pipe.named_steps["classifier"]
        preprocessor = pipe.named_steps["preprocessor"]
        raw_names = list(preprocessor.get_feature_names_out())
        importances = clf.feature_importances_
        agg_names = _aggregate_feature_names(raw_names, orig_features)

        imp_df = (
            pd.DataFrame({"Fitur": agg_names, "Skor": importances})
            .groupby("Fitur", as_index=False)["Skor"]
            .sum()
            .sort_values("Skor", ascending=False)
        )
        imp_df["Persentase (%)"] = (imp_df["Skor"] / imp_df["Skor"].sum() * 100).round(2)
        return imp_df

    # Gaussian Naive Bayes: permutation importance on test data
    X_test = bundle["X_test"]
    y_test = bundle["y_test"]
    # Cap sample size if needed for speed while remaining deterministic
    if len(X_test) > 1000:
        sample_idx = X_test.sample(n=1000, random_state=bundle["random_state"]).index
        X_eval = X_test.loc[sample_idx]
        y_eval = y_test.loc[sample_idx]
    else:
        X_eval = X_test
        y_eval = y_test

    perm = permutation_importance(
        pipe,
        X_eval,
        y_eval,
        n_repeats=5,
        random_state=bundle["random_state"],
        scoring="accuracy",
    )
    imp_df = pd.DataFrame(
        {
            "Fitur": list(X_eval.columns),
            "Skor": np.maximum(perm.importances_mean, 0.0),
        }
    ).sort_values("Skor", ascending=False)
    total = imp_df["Skor"].sum()
    imp_df["Persentase (%)"] = ((imp_df["Skor"] / total * 100) if total > 0 else 0.0).round(2)
    return imp_df


def plot_model_comparison(comparison_df: pd.DataFrame, average_type: str = "Weighted") -> None:
    """Render Apache ECharts grouped bar chart comparing Accuracy, Precision, Recall, and F1-Score."""
    metrics = [
        "Accuracy",
        f"Precision ({average_type})",
        f"Recall ({average_type})",
        f"F1-Score ({average_type})",
    ]
    colors = [config.COLORS["primary"], config.COLORS["secondary"], config.COLORS["accent"]]
    series = []
    for idx, (_, row) in enumerate(comparison_df.iterrows()):
        series.append(
            {
                "name": row["Algoritma"],
                "type": "bar",
                "barMaxWidth": 28,
                "itemStyle": {"color": colors[idx % len(colors)], "borderRadius": [5, 5, 0, 0]},
                "label": {"show": True, "position": "top", "formatter": "{c}%", "fontSize": 10, "color": "#0B1F3A"},
                "data": [round(float(row[m]), 2) for m in metrics],
            }
        )

    options = {
        "title": {**_COMMON_TITLE_STYLE, "text": f"Perbandingan Performa Model ({average_type} Average)"},
        "tooltip": {**_COMMON_TOOLTIP_STYLE, "trigger": "axis", "axisPointer": {"type": "shadow"}},
        "toolbox": _COMMON_TOOLBOX,
        "legend": {"bottom": 14, "textStyle": {"color": "#172B4D"}},
        "grid": {"left": "4%", "right": "4%", "top": 58, "bottom": 56, "containLabel": True},
        "xAxis": {"type": "category", "data": metrics, "axisLabel": {"color": "#172B4D"}},
        "yAxis": {"type": "value", "min": 0, "max": 110, "axisLabel": {"formatter": "{value}%", "color": "#334155"}},
        "series": series,
    }
    render_echart(options, height=420, key=f"ml_comp_{average_type}")


def plot_confusion_matrix_heatmap(
    cm: np.ndarray,
    labels: list[str],
    algo_name: str,
) -> None:
    """Render an interactive Apache ECharts Confusion Matrix heatmap."""
    heat_data = []
    max_val = int(cm.max()) if cm.size else 1
    n_classes = len(labels)
    for r_idx in range(n_classes):
        for c_idx in range(n_classes):
            heat_data.append([c_idx, n_classes - 1 - r_idx, int(cm[r_idx, c_idx])])

    y_labels = list(reversed(labels))
    options = {
        "title": {**_COMMON_TITLE_STYLE, "text": f"Confusion Matrix — {algo_name}"},
        "tooltip": {**_COMMON_TOOLTIP_STYLE, "position": "top"},
        "toolbox": _COMMON_TOOLBOX,
        "grid": {"left": "3%", "right": "10%", "top": 52, "bottom": 68, "containLabel": True},
        "xAxis": {
            "type": "category",
            "data": labels,
            "name": "Prediksi",
            "axisLabel": {"color": "#172B4D", "rotate": 25, "fontSize": 10},
        },
        "yAxis": {
            "type": "category",
            "data": y_labels,
            "name": "Aktual",
            "axisLabel": {"color": "#172B4D", "fontSize": 10},
        },
        "visualMap": {
            "min": 0,
            "max": max(1, max_val),
            "calculable": True,
            "orient": "horizontal",
            "left": "center",
            "bottom": 4,
            "inRange": {"color": ["#EFF6FF", "#93C5FD", "#2563EB", "#0B1F3A"]},
            "textStyle": {"color": "#172B4D"},
        },
        "series": [
            {
                "name": "Jumlah Sampel",
                "type": "heatmap",
                "data": heat_data,
                "label": {"show": True, "fontSize": 10},
            }
        ],
    }
    render_echart(options, height=470, key=f"cm_{algo_name}")


def plot_feature_importance(imp_df: pd.DataFrame, title: str) -> None:
    """Render Apache ECharts horizontal bar chart of feature importance / contribution."""
    ordered = imp_df.sort_values("Skor", ascending=True)
    labels = ordered["Fitur"].tolist()
    vals = [round(float(v), 2) for v in ordered["Persentase (%)"].tolist()]

    options = {
        "title": {**_COMMON_TITLE_STYLE, "text": title},
        "tooltip": {**_COMMON_TOOLTIP_STYLE, "trigger": "axis", "axisPointer": {"type": "shadow"}},
        "toolbox": _COMMON_TOOLBOX,
        "grid": {"left": "3%", "right": "12%", "top": 52, "bottom": 20, "containLabel": True},
        "xAxis": {"type": "value", "axisLabel": {"formatter": "{value}%", "color": "#334155"}},
        "yAxis": {"type": "category", "data": labels, "axisLabel": {"color": "#172B4D", "fontSize": 11}},
        "series": [
            {
                "name": "Kontribusi (%)",
                "type": "bar",
                "data": vals,
                "barMaxWidth": 22,
                "itemStyle": {"color": "#2563EB", "borderRadius": [0, 6, 6, 0]},
                "label": {"show": True, "position": "right", "formatter": "{c}%", "color": "#0B1F3A", "fontWeight": 600},
            }
        ],
    }
    height = max(340, 28 * len(ordered) + 100)
    render_echart(options, height=height, key=f"fi_{title}")
