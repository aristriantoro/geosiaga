"""Single-instance prediction helper using trained GeoSiaga pipelines."""

from typing import Any
import pandas as pd


def predict_disaster(
    bundle: dict[str, Any],
    input_data: dict[str, Any],
    algorithms: list[str],
) -> list[dict[str, Any]]:
    """
    Run classification for a single input record using the exact fitted pipelines.

    Returns a list of prediction results per selected algorithm.
    """
    features = bundle["features"]
    row_df = pd.DataFrame([{col: input_data[col] for col in features}])

    results: list[dict[str, Any]] = []
    for algo in algorithms:
        if algo not in bundle["pipelines"]:
            continue
        pipe = bundle["pipelines"][algo]
        pred_label = str(pipe.predict(row_df)[0])

        prob_df = None
        top_prob = None
        if hasattr(pipe, "predict_proba"):
            probs = pipe.predict_proba(row_df)[0]
            classes = list(pipe.classes_)
            prob_df = (
                pd.DataFrame(
                    {
                        "Jenis Bencana": classes,
                        "Probabilitas (%)": (probs * 100).round(2),
                    }
                )
                .sort_values("Probabilitas (%)", ascending=False)
                .reset_index(drop=True)
            )
            top_prob = float(prob_df.iloc[0]["Probabilitas (%)"])

        results.append(
            {
                "algorithm": algo,
                "prediction": pred_label,
                "confidence": top_prob,
                "probabilities": prob_df,
            }
        )

    return results
