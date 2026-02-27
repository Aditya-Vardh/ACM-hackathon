"""
fraud_detection.py
------------------
Isolation Forest anomaly detection engine.
Flags hospitals with abnormal billing/claim patterns.
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

from backend.preprocessing import get_feature_matrix


def run_isolation_forest(df: pd.DataFrame, contamination: float = 0.25) -> pd.DataFrame:
    """
    Train an Isolation Forest on the processed dataframe and
    annotate each hospital with an anomaly flag and anomaly score.

    Parameters
    ----------
    df           : Preprocessed hospital DataFrame (all columns present)
    contamination: Expected proportion of anomalies (default 25%)

    Returns
    -------
    pd.DataFrame with two new columns:
        - anomaly_flag  : 1 = fraudulent, 0 = normal
        - anomaly_score : Raw Isolation Forest decision score
                          (more negative = more anomalous)
    """
    df = df.copy()

    # Extract numeric features only
    X = get_feature_matrix(df)

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # Fit Isolation Forest
    model = IsolationForest(
        n_estimators=200,
        contamination=contamination,
        random_state=42,
        n_jobs=-1,
    )
    model.fit(X_scaled)

    # -1 = anomaly, +1 = normal  ->  remap to 1/0
    raw_predictions = model.predict(X_scaled)
    df["anomaly_flag"] = np.where(raw_predictions == -1, 1, 0)

    # decision_function: lower (more negative) = more anomalous
    df["anomaly_score"] = model.decision_function(X_scaled)

    flagged = df["anomaly_flag"].sum()
    print(f"[FraudDetection] Flagged {flagged} / {len(df)} hospitals as anomalous")
    return df
