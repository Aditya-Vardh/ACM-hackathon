"""
preprocessing.py
----------------
Cleans and aggregates the raw claims dataframe.
All original columns are preserved throughout.
"""

import pandas as pd
import numpy as np


# Features the ML model will use for anomaly detection
ML_FEATURES = [
    "total_claims",
    "avg_claim_amount",
    "total_billed",
    "readmission_rate",
    "procedure_diversity",
    "package_upcoding_rate",
    "duplicate_claims",
]


def preprocess(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean data, handle missing values, and engineer derived features.
    Returns the enriched DataFrame with all original columns intact.
    """
    df = df.copy()

    # --- Fill missing numeric values with column medians ---
    for col in ML_FEATURES:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
            df[col] = df[col].fillna(df[col].median())

    # --- Derived features ---
    # Average procedures per claim (lower = more suspicious)
    df["procedures_per_claim"] = (
        df["procedure_diversity"] / df["total_claims"].replace(0, np.nan)
    ).fillna(0)

    # Billing concentration ratio (high = suspicious)
    df["billing_concentration"] = (
        df["avg_claim_amount"] / df["total_billed"].replace(0, np.nan)
    ).fillna(0)

    # Duplicate claim ratio
    df["duplicate_ratio"] = (
        df["duplicate_claims"] / df["total_claims"].replace(0, np.nan)
    ).fillna(0)

    print(f"[Preprocessing] Pipeline complete. Shape: {df.shape}")
    return df


def get_feature_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """
    Extract the feature columns used for ML model training/scoring.
    Returns only the ML feature columns (no metadata).
    """
    extended_features = ML_FEATURES + [
        "procedures_per_claim",
        "billing_concentration",
        "duplicate_ratio",
    ]
    available = [f for f in extended_features if f in df.columns]
    return df[available].copy()
