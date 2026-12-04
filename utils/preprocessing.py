"""Data preprocessing and sklearn pipeline builders (leakage-free)."""

from typing import Tuple
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

import config


def prepare_ml_data(
    df: pd.DataFrame,
    feature_cols: list[str],
) -> Tuple[pd.DataFrame, pd.Series, pd.DataFrame]:
    """
    Prepare feature matrix X and target y from raw dataframe.

    Explicitly excludes identifier/leakage columns defined in config.EXCLUDED_COLS.
    Returns (X, y, class_distribution_df).
    """
    # Drop excluded columns from any accidental inclusion
    safe_features = [c for c in feature_cols if c not in config.EXCLUDED_COLS]

    missing_feats = [c for c in safe_features if c not in df.columns]
    if missing_feats:
        raise ValueError(f"Fitur tidak ditemukan pada dataset: {', '.join(missing_feats)}")

    if config.TARGET_COL not in df.columns:
        raise ValueError(f"Kolom target '{config.TARGET_COL}' tidak ditemukan.")

    work_df = df[safe_features + [config.TARGET_COL]].copy()
    work_df = work_df.dropna(subset=[config.TARGET_COL])

    X = work_df[safe_features].copy()
    y = work_df[config.TARGET_COL].astype(str).str.strip()

    for col in safe_features:
        if col in config.CATEGORICAL_FEATURES:
            X[col] = X[col].fillna("Tidak Diketahui").astype(str).str.strip()
        else:
            X[col] = pd.to_numeric(X[col], errors="coerce")

    class_dist = y.value_counts().reset_index()
    class_dist.columns = [config.TARGET_COL, "Jumlah Sampel"]
    class_dist["Persentase (%)"] = (class_dist["Jumlah Sampel"] / len(y) * 100).round(2)

    return X, y, class_dist


def build_preprocessor(feature_cols: list[str], scale_numeric: bool = False) -> ColumnTransformer:
    """
    Build a ColumnTransformer for categorical and numeric features.

    Must be fit ONLY on training data to prevent data leakage.
    """
    cat_cols = [c for c in feature_cols if c in config.CATEGORICAL_FEATURES]
    num_cols = [c for c in feature_cols if c not in config.CATEGORICAL_FEATURES]

    cat_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]
    )

    num_steps: list[tuple[str, object]] = [("imputer", SimpleImputer(strategy="median"))]
    if scale_numeric:
        num_steps.append(("scaler", StandardScaler()))
    num_pipeline = Pipeline(steps=num_steps)

    transformers = []
    if cat_cols:
        transformers.append(("cat", cat_pipeline, cat_cols))
    if num_cols:
        transformers.append(("num", num_pipeline, num_cols))

    return ColumnTransformer(transformers=transformers, remainder="drop")
