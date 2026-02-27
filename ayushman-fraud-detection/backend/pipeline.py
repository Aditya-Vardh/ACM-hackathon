"""
pipeline.py
-----------
Orchestrates the full fraud detection pipeline in one call.
Usage:
    from backend.pipeline import run_pipeline
    df = run_pipeline()
"""

from backend.data_loader      import load_claims
from backend.preprocessing    import preprocess
from backend.fraud_detection  import run_isolation_forest
from backend.risk_scoring     import compute_risk_score
from backend.recommendation   import generate_recommendations


def run_pipeline(filepath=None, contamination=0.25):
    """
    Execute the complete SwasthyaGuard analytics pipeline.

    Steps
    -----
    1. Load raw claims CSV
    2. Clean & engineer features
    3. Run Isolation Forest anomaly detection
    4. Compute 0-100 risk scores & categories
    5. Generate AI explanations & audit recommendations

    Returns
    -------
    pd.DataFrame — fully enriched hospital dataset ready for dashboard
    """
    print("\n=== SwasthyaGuard Pipeline Starting ===")
    df = load_claims(filepath)
    df = preprocess(df)
    df = run_isolation_forest(df, contamination=contamination)
    df = compute_risk_score(df)
    df = generate_recommendations(df)
    print(f"=== Pipeline Complete | {len(df)} hospitals processed ===\n")
    return df
