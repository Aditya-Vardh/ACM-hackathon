"""
risk_scoring.py
---------------
Converts raw anomaly scores into human-readable risk tiers
and assigns audit priority levels.
"""

import pandas as pd
import numpy as np


def compute_risk_score(df: pd.DataFrame) -> pd.DataFrame:
    """
    Generate a 0-100 risk score for every hospital based on
    multiple fraud indicators and the Isolation Forest output.

    Scoring components (weighted sum):
      30% - Isolation Forest anomaly_score (normalized, inverted)
      20% - package_upcoding_rate
      20% - readmission_rate
      15% - duplicate_ratio
      15% - avg_claim_amount (z-score based)
    """
    df = df.copy()

    def minmax(series):
        """Normalize a series to [0, 1]. Returns 0 if constant."""
        lo, hi = series.min(), series.max()
        if hi == lo:
            return pd.Series(0.0, index=series.index)
        return (series - lo) / (hi - lo)

    # Invert anomaly_score so HIGHER = more suspicious
    inverted_anomaly = -df["anomaly_score"]
    w_anomaly    = minmax(inverted_anomaly)         * 30
    w_upcoding   = minmax(df["package_upcoding_rate"]) * 20
    w_readmit    = minmax(df["readmission_rate"])   * 20
    w_duplicate  = minmax(df["duplicate_ratio"])    * 15
    w_claim_amt  = minmax(df["avg_claim_amount"])   * 15

    df["risk_score"] = (
        w_anomaly + w_upcoding + w_readmit + w_duplicate + w_claim_amt
    ).round(1)

    # --- Risk category ---
    def categorise(score):
        if score >= 70:
            return "CRITICAL"
        elif score >= 50:
            return "HIGH"
        elif score >= 30:
            return "MEDIUM"
        else:
            return "LOW"

    df["risk_category"] = df["risk_score"].apply(categorise)

    # --- Audit priority ---
    priority_map = {
        "CRITICAL": "IMMEDIATE AUDIT",
        "HIGH":     "SCHEDULED AUDIT",
        "MEDIUM":   "MONITOR",
        "LOW":      "SAFE",
    }
    df["audit_priority"] = df["risk_category"].map(priority_map)

    print("[RiskScoring] Risk scores computed successfully")
    return df
