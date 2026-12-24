"""Optional reconstruction of the early logistic baseline using the private training CSV.

Run from the repository root. Only ten aggregated score bands are written.
The course CSV and impression-level predictions stay out of the repository.
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

CATEGORICAL = [
    "ad_format_code", "audience_segment_code", "ad_placement_code",
    "traffic_channel", "device_platform",
]
UNAVAILABLE = [
    "previous_publisher_tenure_days", "current_publisher_tenure_days",
    "cookie_age_days", "session_elapsed_minutes", "device_distinct_users_8w",
]


def prepare(frame):
    """Keep a flag for unavailable values without masking valid signed scores."""
    X = frame.copy()
    for name in UNAVAILABLE:
        absent = X[name].eq(-1)
        X[f"{name}_unavailable"] = absent.astype(int)
        X.loc[absent, name] = np.nan
    X[CATEGORICAL] = X[CATEGORICAL].fillna("Missing").astype(str)
    return X


def estimate(frame):
    labels = frame["clicked"]
    if frame.shape != (60000, 35) or labels.value_counts().to_dict() != {0: 59191, 1: 809}:
        raise ValueError("Expected the labeled QM 571 training data with 809 clicks.")
    X = frame.drop(columns="clicked")
    train, valid, y_train, y_valid = train_test_split(
        X, labels, stratify=labels, test_size=0.20, random_state=42
    )
    train, valid = prepare(train), prepare(valid)
    numeric = [col for col in train.columns if col not in CATEGORICAL]
    transform = ColumnTransformer([
        ("numeric", make_pipeline(SimpleImputer(strategy="median", add_indicator=True),
                                  StandardScaler()), numeric),
        ("category", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
    ])
    model = make_pipeline(transform, LogisticRegression(C=1.0, max_iter=1000))
    model.fit(train, y_train)
    return y_valid.to_numpy(), model.predict_proba(valid)[:, 1]


def summarize(labels, scores):
    """Sort descending and split into equal bands, keeping input order for ties."""
    if len(scores) != len(labels) or len(scores) == 0 or len(scores) % 10:
        raise ValueError("Expected matched arrays and ten equally sized bands.")
    if not np.isfinite(scores).all() or not np.isin(labels, [0, 1]).all():
        raise ValueError("Expected finite scores and binary outcomes.")
    order = np.argsort(-np.asarray(scores), kind="stable")
    ranked = np.asarray(labels)[order].reshape(10, -1)
    return pd.DataFrame({
        "decile": np.arange(1, 11),
        "impressions": ranked.shape[1],
        "clicks": ranked.sum(axis=1),
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, help="Private labeled training CSV")
    parser.add_argument("--output", type=Path, default=Path("build/deciles.csv"))
    args = parser.parse_args()
    if args.csv.resolve() == args.output.resolve():
        parser.error("The output must differ from the training file.")
    labels, scores = estimate(pd.read_csv(args.csv))
    deciles = summarize(labels, scores)
    print(f"ROC-AUC {roc_auc_score(labels, scores):.6f}")
    print(f"Average precision {average_precision_score(labels, scores):.6f}")
    print(deciles.to_string(index=False))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    deciles.to_csv(args.output, index=False)


if __name__ == "__main__":
    main()
