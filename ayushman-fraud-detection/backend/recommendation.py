"""
recommendation.py
-----------------
AI Explanation Engine and Audit Recommendation Agent.

For each hospital this module:
  1. Explains WHY it was flagged (human-readable reasoning)
  2. Recommends a specific audit action
"""

import pandas as pd


# Thresholds used to trigger explanations
THRESHOLDS = {
    "avg_claim_amount":       60000,   # INR per claim
    "readmission_rate":       0.15,    # 15%
    "package_upcoding_rate":  0.20,    # 20%
    "duplicate_claims":       30,      # count
    "duplicate_ratio":        0.02,    # 2% of total claims
    "procedure_diversity":    8,       # distinct procedures (low = suspicious)
}


def _explain_hospital(row: pd.Series) -> str:
    """
    Generate a plain-English explanation of fraud signals for one hospital.
    Returns a formatted string with bullet points.
    """
    reasons = []

    if row.get("avg_claim_amount", 0) > THRESHOLDS["avg_claim_amount"]:
        reasons.append(
            f"Average claim amount ₹{row['avg_claim_amount']:,.0f} exceeds safe threshold "
            f"of ₹{THRESHOLDS['avg_claim_amount']:,} — possible inflated billing."
        )

    if row.get("readmission_rate", 0) > THRESHOLDS["readmission_rate"]:
        rate_pct = row["readmission_rate"] * 100
        reasons.append(
            f"Readmission rate of {rate_pct:.1f}% is abnormally high "
            f"(safe benchmark: {THRESHOLDS['readmission_rate']*100:.0f}%) — "
            "may indicate premature discharge to generate repeat billing."
        )

    if row.get("package_upcoding_rate", 0) > THRESHOLDS["package_upcoding_rate"]:
        upc_pct = row["package_upcoding_rate"] * 100
        reasons.append(
            f"Package upcoding rate of {upc_pct:.1f}% detected — hospital may be "
            "billing higher-cost procedure packages than actually performed."
        )

    if row.get("duplicate_claims", 0) > THRESHOLDS["duplicate_claims"]:
        reasons.append(
            f"{int(row['duplicate_claims'])} duplicate claims identified — "
            "strong indicator of systematic claim fraud."
        )

    if row.get("procedure_diversity", 99) < THRESHOLDS["procedure_diversity"]:
        reasons.append(
            f"Procedure diversity score of {int(row['procedure_diversity'])} is very low — "
            "hospital may be repeatedly billing a narrow set of high-value procedures."
        )

    if not reasons:
        reasons.append(
            "No single indicator crosses a critical threshold; "
            "AI model flagged statistical outlier behaviour across combined metrics."
        )

    return " | ".join(reasons)


def _recommend_action(row: pd.Series) -> str:
    """
    Return the specific recommended audit action based on risk category.
    """
    action_map = {
        "CRITICAL": (
            "🔴 IMMEDIATE AUDIT — Deploy a Central Vigilance Team within 72 hours. "
            "Freeze new empanelment approvals. Cross-verify patient records with "
            "State Health Agency database. Issue show-cause notice."
        ),
        "HIGH": (
            "🟠 SCHEDULED AUDIT — Place hospital under enhanced monitoring. "
            "Conduct desk review of top 50 claims by value. "
            "Request original treatment records and discharge summaries. "
            "Schedule on-site inspection within 30 days."
        ),
        "MEDIUM": (
            "🟡 MONITOR — Flag for quarterly data review. "
            "Activate automated claim-level alerts for next billing cycle. "
            "Request hospital management response on anomalous metrics."
        ),
        "LOW": (
            "🟢 SAFE — No immediate action required. "
            "Continue routine annual empanelment review."
        ),
    }
    return action_map.get(row.get("risk_category", "LOW"), "Review recommended.")


def generate_recommendations(df: pd.DataFrame) -> pd.DataFrame:
    """
    Enrich the dataframe with AI explanation and recommended action columns.

    Returns
    -------
    pd.DataFrame with two additional columns:
        - ai_explanation   : Plain-English fraud reasoning
        - recommended_action: Specific audit action
    """
    df = df.copy()
    df["ai_explanation"]    = df.apply(_explain_hospital, axis=1)
    df["recommended_action"] = df.apply(_recommend_action, axis=1)
    print("[Recommendation] Explanations and actions generated")
    return df
