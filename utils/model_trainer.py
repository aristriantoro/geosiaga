"""Model training, persistence, and caching for GeoSiaga."""

from pathlib import Path
from typing import Any
import joblib
import pandas as pd
import streamlit as st
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import GaussianNB
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier

import config
from utils.preprocessing import build_preprocessor, prepare_ml_data


def _create_estimator(algo_name: str, random_state: int) -> Any:
    """Instantiate the requested scikit-learn classifier."""
    if algo_name == "Decision Tree":
        return DecisionTreeClassifier(
            max_depth=12,
            min_samples_split=5,
            random_state=random_state,
        )
    if algo_name == "Random Forest":
        return RandomForestClassifier(
            n_estimators=150,
            max_depth=16,
            min_samples_split=4,
            random_state=random_state,
            n_jobs=-1,
        )
    if algo_name == "Naive Bayes":
        return GaussianNB(var_smoothing=1e-6)
    raise ValueError(f"Algoritma tidak dikenal: {algo_name}")


def train_models(
    df: pd.DataFrame,
    experiment_name: str,
    test_size: float = 0.2,
    random_state: int = 42,
    selected_algorithms: list[str] | None = None,
) -> dict[str, Any]:
    """
    Train selected ML models using a single stratified train-test split.

    Preprocessing is fit strictly inside each Pipeline on X_train only.
    """
    exp_cfg = config.EXPERIMENTS[experiment_name]
    feature_cols = exp_cfg["features"]
    algos = selected_algorithms or config.ALGORITHMS

    X, y, class_dist = prepare_ml_data(df, feature_cols)

    # Stratified split so all classes are represented proportionally
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=test_size,
        random_state=random_state,
        stratify=y,
    )

    trained_pipelines: dict[str, Pipeline] = {}
    for algo in algos:
        scale_num = algo == "Naive Bayes"
        preprocessor = build_preprocessor(feature_cols, scale_numeric=scale_num)
        estimator = _create_estimator(algo, random_state=random_state)
        pipe = Pipeline(
            steps=[
                ("preprocessor", preprocessor),
                ("classifier", estimator),
            ]
        )
        pipe.fit(X_train, y_train)
        trained_pipelines[algo] = pipe

    # Store province -> regencies mapping for prediction form dropdowns
    prov_kab_map = (
        df.groupby("Provinsi")["Kabupaten"]
        .unique()
        .apply(lambda arr: sorted(arr.tolist()))
        .to_dict()
    )

    bundle = {
        "experiment_name": experiment_name,
        "experiment_key": exp_cfg["key"],
        "uses_post_event": exp_cfg["uses_post_event"],
        "features": feature_cols,
        "algorithms": algos,
        "test_size": test_size,
        "random_state": random_state,
        "classes": sorted(y.unique().tolist()),
        "class_distribution": class_dist,
        "train_size": len(X_train),
        "test_size_rows": len(X_test),
        "X_train": X_train,
        "X_test": X_test,
        "y_train": y_train,
        "y_test": y_test,
        "pipelines": trained_pipelines,
        "prov_kab_map": prov_kab_map,
    }
    return bundle


def get_bundle_path(exp_key: str) -> Path:
    """Return the joblib file path for a given experiment key."""
    config.MODELS_DIR.mkdir(parents=True, exist_ok=True)
    return config.MODELS_DIR / f"geosiaga_{exp_key}_bundle.joblib"


def save_model_bundle(bundle: dict[str, Any]) -> Path:
    """Persist trained model bundle to disk using joblib."""
    path = get_bundle_path(bundle["experiment_key"])
    joblib.dump(bundle, path, compress=3)
    return path


@st.cache_resource(show_spinner=False)
def load_model_bundle(path_str: str) -> dict[str, Any] | None:
    """Load a persisted model bundle from disk."""
    path = Path(path_str)
    if not path.exists():
        return None
    return joblib.load(path)


def list_saved_bundles() -> dict[str, Path]:
    """Return available saved model bundles mapped by experiment key."""
    available: dict[str, Path] = {}
    for exp_cfg in config.EXPERIMENTS.values():
        p = get_bundle_path(exp_cfg["key"])
        if p.exists():
            available[exp_cfg["key"]] = p
    return available
