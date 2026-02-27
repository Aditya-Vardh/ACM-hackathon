"""
report_generator.py
-------------------
Generates downloadable PDF audit reports for individual hospitals
using the ReportLab library. Falls back to a plain-text report
if ReportLab is unavailable.
"""

import io
import datetime
import pandas as pd

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
    )
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False


# Color palette matching the dashboard
DARK_BG   = colors.HexColor("#0D1117")
ACCENT    = colors.HexColor("#00D4FF")
DANGER    = colors.HexColor("#FF4B4B")
WARNING   = colors.HexColor("#FFB400")
SUCCESS   = colors.HexColor("#00FF88")
MEDIUM    = colors.HexColor("#FF8C00") if REPORTLAB_AVAILABLE else None
TEXT      = colors.HexColor("#E8EAF0") if REPORTLAB_AVAILABLE else None


def _risk_color(category: str):
    mapping = {
        "CRITICAL": DANGER,
        "HIGH":     WARNING,
        "MEDIUM":   MEDIUM,
        "LOW":      SUCCESS,
    }
    return mapping.get(category, colors.white) if REPORTLAB_AVAILABLE else None


def generate_pdf_report(row: pd.Series) -> bytes:
    """
    Generate a PDF audit report for a single hospital row.

    Parameters
    ----------
    row : pd.Series — one row from the scored + explained dataframe

    Returns
    -------
    bytes — the PDF file content, ready for st.download_button
    """
    if not REPORTLAB_AVAILABLE:
        return _generate_text_report(row).encode("utf-8")

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=2*cm,
        rightMargin=2*cm,
        topMargin=2*cm,
        bottomMargin=2*cm,
    )

    styles = getSampleStyleSheet()
    story  = []

    # ------------------------------------------------------------------
    # Helper styles
    # ------------------------------------------------------------------
    title_style = ParagraphStyle(
        "Title",
        parent=styles["Title"],
        fontSize=20,
        textColor=ACCENT,
        spaceAfter=6,
    )
    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.grey,
        spaceAfter=12,
    )
    section_style = ParagraphStyle(
        "Section",
        parent=styles["Heading2"],
        fontSize=12,
        textColor=ACCENT,
        spaceBefore=14,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "Body",
        parent=styles["Normal"],
        fontSize=9,
        leading=14,
        textColor=colors.black,
    )

    # ------------------------------------------------------------------
    # Header
    # ------------------------------------------------------------------
    story.append(Paragraph("🏥 SwasthyaGuard — Audit Intelligence Report", title_style))
    story.append(Paragraph(
        f"Ayushman Bharat PM-JAY | National Health Authority | "
        f"Generated: {datetime.datetime.now().strftime('%d %b %Y, %H:%M IST')}",
        subtitle_style,
    ))
    story.append(HRFlowable(width="100%", thickness=1, color=ACCENT))
    story.append(Spacer(1, 0.4*cm))

    # ------------------------------------------------------------------
    # Hospital identity table
    # ------------------------------------------------------------------
    story.append(Paragraph("HOSPITAL PROFILE", section_style))

    risk_cat  = str(row.get("risk_category", "N/A"))
    risk_col  = _risk_color(risk_cat)

    identity_data = [
        ["Hospital ID",       str(row.get("hospital_id", "N/A")),
         "Hospital Name",     str(row.get("hospital_name", "N/A"))],
        ["District",          str(row.get("district", "N/A")),
         "State",             str(row.get("state", "N/A"))],
        ["Empanelment Year",  str(row.get("empanelment_year", "N/A")),
         "Risk Category",     risk_cat],
        ["Risk Score",        f"{row.get('risk_score', 0):.1f} / 100",
         "Audit Priority",    str(row.get("audit_priority", "N/A"))],
    ]

    id_table = Table(identity_data, colWidths=[3*cm, 5*cm, 3.5*cm, 5*cm])
    id_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F5F7FA")),
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#E8EDF5")),
        ("BACKGROUND", (2, 0), (2, -1), colors.HexColor("#E8EDF5")),
        ("FONTNAME",   (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE",   (0, 0), (-1, -1), 9),
        ("FONTNAME",   (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME",   (2, 0), (2, -1), "Helvetica-Bold"),
        ("GRID",       (0, 0), (-1, -1), 0.5, colors.HexColor("#CDD5E0")),
        ("PADDING",    (0, 0), (-1, -1), 6),
        # Highlight risk score cell
        ("TEXTCOLOR",  (1, 3), (1, 3), risk_col),
        ("FONTNAME",   (1, 3), (1, 3), "Helvetica-Bold"),
        ("FONTSIZE",   (1, 3), (1, 3), 11),
    ]))
    story.append(id_table)
    story.append(Spacer(1, 0.4*cm))

    # ------------------------------------------------------------------
    # Claims metrics table
    # ------------------------------------------------------------------
    story.append(Paragraph("CLAIMS METRICS", section_style))

    metrics_data = [
        ["Metric", "Value", "Risk Signal"],
        ["Total Claims Filed",
         f"{int(row.get('total_claims', 0)):,}",
         "High volume may mask duplicate claims"],
        ["Avg Claim Amount (₹)",
         f"₹{row.get('avg_claim_amount', 0):,.0f}",
         "High avg = possible upcoding"],
        ["Total Billed (₹)",
         f"₹{row.get('total_billed', 0):,.0f}",
         "Cross-check against treatment records"],
        ["Readmission Rate",
         f"{row.get('readmission_rate', 0)*100:.1f}%",
         "> 15% is a strong fraud signal"],
        ["Procedure Diversity",
         f"{int(row.get('procedure_diversity', 0))} types",
         "< 8 types = narrow billing pattern"],
        ["Package Upcoding Rate",
         f"{row.get('package_upcoding_rate', 0)*100:.1f}%",
         "> 20% requires investigation"],
        ["Duplicate Claims",
         f"{int(row.get('duplicate_claims', 0))}",
         "> 30 is critical threshold"],
    ]

    m_table = Table(metrics_data, colWidths=[5*cm, 4*cm, 7.5*cm])
    m_table.setStyle(TableStyle([
        ("BACKGROUND",  (0, 0), (-1, 0),  colors.HexColor("#1E3A5F")),
        ("TEXTCOLOR",   (0, 0), (-1, 0),  colors.white),
        ("FONTNAME",    (0, 0), (-1, 0),  "Helvetica-Bold"),
        ("FONTNAME",    (0, 1), (0, -1),  "Helvetica-Bold"),
        ("FONTSIZE",    (0, 0), (-1, -1), 9),
        ("GRID",        (0, 0), (-1, -1), 0.5, colors.HexColor("#CDD5E0")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#F5F7FA")]),
        ("PADDING",     (0, 0), (-1, -1), 6),
    ]))
    story.append(m_table)
    story.append(Spacer(1, 0.4*cm))

    # ------------------------------------------------------------------
    # AI Explanation
    # ------------------------------------------------------------------
    story.append(Paragraph("AI FRAUD EXPLANATION", section_style))
    explanation = str(row.get("ai_explanation", "No explanation available."))
    # Replace pipe separators with line breaks for readability
    formatted = explanation.replace(" | ", "<br/><br/>• ")
    story.append(Paragraph(f"• {formatted}", body_style))
    story.append(Spacer(1, 0.4*cm))

    # ------------------------------------------------------------------
    # Recommended Action
    # ------------------------------------------------------------------
    story.append(Paragraph("RECOMMENDED AUDIT ACTION", section_style))
    action = str(row.get("recommended_action", "Review recommended."))
    story.append(Paragraph(action, body_style))
    story.append(Spacer(1, 0.6*cm))

    # ------------------------------------------------------------------
    # Footer
    # ------------------------------------------------------------------
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.grey))
    story.append(Spacer(1, 0.2*cm))
    story.append(Paragraph(
        "This report is auto-generated by SwasthyaGuard AI Platform. "
        "For official use only. National Health Authority, Government of India.",
        ParagraphStyle("Footer", parent=styles["Normal"],
                       fontSize=7, textColor=colors.grey),
    ))

    doc.build(story)
    return buffer.getvalue()


def _generate_text_report(row: pd.Series) -> str:
    """Fallback plain-text report when ReportLab is not installed."""
    lines = [
        "=" * 70,
        "SWASTHYAGUARD — AUDIT INTELLIGENCE REPORT",
        "Ayushman Bharat PM-JAY | National Health Authority",
        f"Generated: {datetime.datetime.now().strftime('%d %b %Y, %H:%M IST')}",
        "=" * 70,
        "",
        "HOSPITAL PROFILE",
        "-" * 40,
        f"Hospital ID      : {row.get('hospital_id', 'N/A')}",
        f"Hospital Name    : {row.get('hospital_name', 'N/A')}",
        f"District / State : {row.get('district', 'N/A')}, {row.get('state', 'N/A')}",
        f"Empanelment Year : {row.get('empanelment_year', 'N/A')}",
        f"Risk Score       : {row.get('risk_score', 0):.1f} / 100",
        f"Risk Category    : {row.get('risk_category', 'N/A')}",
        f"Audit Priority   : {row.get('audit_priority', 'N/A')}",
        "",
        "CLAIMS METRICS",
        "-" * 40,
        f"Total Claims     : {int(row.get('total_claims', 0)):,}",
        f"Avg Claim Amt    : INR {row.get('avg_claim_amount', 0):,.0f}",
        f"Total Billed     : INR {row.get('total_billed', 0):,.0f}",
        f"Readmission Rate : {row.get('readmission_rate', 0)*100:.1f}%",
        f"Upcoding Rate    : {row.get('package_upcoding_rate', 0)*100:.1f}%",
        f"Duplicate Claims : {int(row.get('duplicate_claims', 0))}",
        "",
        "AI FRAUD EXPLANATION",
        "-" * 40,
        str(row.get("ai_explanation", "N/A")).replace(" | ", "\n• "),
        "",
        "RECOMMENDED ACTION",
        "-" * 40,
        str(row.get("recommended_action", "N/A")),
        "",
        "=" * 70,
        "CONFIDENTIAL — FOR OFFICIAL USE ONLY",
        "=" * 70,
    ]
    return "\n".join(lines)
