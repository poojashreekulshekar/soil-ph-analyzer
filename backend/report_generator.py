"""
PDF Report Generator Module
Generates professional PDF reports using ReportLab.
"""

import os
import json
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch, mm
    from reportlab.lib.colors import HexColor
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
        HRFlowable, KeepTogether,
    )
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False
    logger.warning("ReportLab not installed. PDF generation will be disabled.")

# Colors
GREEN_DARK = HexColor("#1b5e20")
GREEN_PRIMARY = HexColor("#2e7d32")
GREEN_LIGHT = HexColor("#e8f5e9")
AMBER = HexColor("#ff8f00")
BROWN = HexColor("#795548")
TEXT_DARK = HexColor("#333333")
TEXT_MUTED = HexColor("#666666")


def generate_pdf_report(data: dict, output_path: str = None) -> str | None:
    """
    Generate a professional PDF report for a soil analysis.

    Args:
        data: Analysis result dictionary containing all fields.
        output_path: Path to save the PDF. If None, auto-generates one.

    Returns:
        Path to the generated PDF file, or None if generation failed.
    """
    if not REPORTLAB_AVAILABLE:
        logger.error("ReportLab is not installed. Cannot generate PDF.")
        return None

    if output_path is None:
        reports_dir = os.path.join(
            os.path.dirname(os.path.dirname(__file__)), "reports"
        )
        os.makedirs(reports_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = os.path.join(reports_dir, f"soil_report_{timestamp}.pdf")

    try:
        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            rightMargin=40, leftMargin=40,
            topMargin=40, bottomMargin=40,
        )
        styles = getSampleStyleSheet()
        elements = []

        # Custom styles
        title_style = ParagraphStyle(
            "CustomTitle",
            parent=styles["Title"],
            fontSize=22,
            textColor=GREEN_DARK,
            spaceAfter=6,
            alignment=TA_CENTER,
        )
        subtitle_style = ParagraphStyle(
            "CustomSubtitle",
            parent=styles["Normal"],
            fontSize=11,
            textColor=TEXT_MUTED,
            alignment=TA_CENTER,
            spaceAfter=16,
        )
        heading_style = ParagraphStyle(
            "CustomHeading",
            parent=styles["Heading2"],
            fontSize=14,
            textColor=GREEN_PRIMARY,
            spaceBefore=16,
            spaceAfter=8,
        )
        body_style = ParagraphStyle(
            "CustomBody",
            parent=styles["Normal"],
            fontSize=10,
            textColor=TEXT_DARK,
            leading=14,
        )

        # --- Title ---
        elements.append(Paragraph("🌱 Soil pH Analyser — Analysis Report", title_style))
        elements.append(Paragraph(
            f"Generated: {data.get('timestamp', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))} | "
            f"MCA Mini Project",
            subtitle_style,
        ))
        elements.append(HRFlowable(width="100%", thickness=2, color=GREEN_PRIMARY))
        elements.append(Spacer(1, 12))

        # --- Basic Info Table ---
        info_data = [
            ["Parameter", "Value"],
            ["Date & Time", data.get("timestamp", "N/A")],
            ["Location", data.get("location", "N/A")],
            ["Soil Type", data.get("soil_type", "N/A")],
            ["Sample Date", data.get("sample_date", "N/A")],
            ["Previous Crop", data.get("previous_crop", "N/A")],
        ]
        elements.append(Paragraph("📋 Report Details", heading_style))
        elements.append(_styled_table(info_data))
        elements.append(Spacer(1, 8))

        # --- Soil Parameters ---
        param_data = [
            ["Parameter", "Value", "Unit"],
            ["Soil pH", str(data.get("soil_ph", "N/A")), ""],
            ["Nitrogen (N)", str(data.get("nitrogen", "N/A")), "kg/ha"],
            ["Phosphorus (P)", str(data.get("phosphorus", "N/A")), "kg/ha"],
            ["Potassium (K)", str(data.get("potassium", "N/A")), "kg/ha"],
        ]
        elements.append(Paragraph("🌍 Soil Parameters", heading_style))
        elements.append(_styled_table(param_data))
        elements.append(Spacer(1, 8))

        # --- Soil Classification ---
        elements.append(Paragraph("🌍 Soil Classification", heading_style))
        classification = data.get("soil_classification", "N/A")
        elements.append(Paragraph(f"<b>Classification:</b> {classification}", body_style))
        elements.append(Spacer(1, 8))

        # --- Nutrient Assessment ---
        elements.append(Paragraph("🧬 Nutrient Assessment", heading_style))
        nutrient_data = [["Nutrient", "Value", "Status", "Optimal Range"]]
        nutrient_assessment = data.get("nutrient_assessment", {})
        if isinstance(nutrient_assessment, str):
            try:
                nutrient_assessment = json.loads(nutrient_assessment)
            except json.JSONDecodeError:
                nutrient_assessment = {}

        for key in ["nitrogen", "phosphorus", "potassium"]:
            n = nutrient_assessment.get(key, {})
            nutrient_data.append([
                n.get("nutrient", key).capitalize(),
                str(n.get("value", "N/A")),
                n.get("status", "N/A"),
                n.get("optimal_range", "N/A"),
            ])
        elements.append(_styled_table(nutrient_data))
        elements.append(Spacer(1, 8))

        # --- Health Score ---
        elements.append(Paragraph("💊 Soil Health Score", heading_style))
        score = data.get("health_score", "N/A")
        category = data.get("health_category", "N/A")
        elements.append(Paragraph(
            f"<b>Score: {score}/100</b> — Category: <b>{category}</b>", body_style
        ))
        elements.append(Spacer(1, 8))

        # --- Fertilizer Recommendations ---
        elements.append(Paragraph("🌾 Fertilizer Recommendations (Top 3)", heading_style))
        fert_recs = data.get("fertilizer_recommendations", [])
        if isinstance(fert_recs, str):
            try:
                fert_recs = json.loads(fert_recs)
            except json.JSONDecodeError:
                fert_recs = []

        for rec in fert_recs:
            rank = rec.get("rank", "")
            name = rec.get("name", "N/A")
            comp = rec.get("composition", "")
            use = rec.get("use", "")
            app = rec.get("application", "")
            expl = rec.get("explanation", "")

            elements.append(Paragraph(
                f"<b>#{rank} {name}</b> ({comp})", body_style
            ))
            elements.append(Paragraph(f"Use: {use}", body_style))
            elements.append(Paragraph(f"Application: {app}", body_style))
            elements.append(Paragraph(f"<i>Reason: {expl}</i>", body_style))
            elements.append(Spacer(1, 6))

        # --- Crop Suggestions ---
        elements.append(Paragraph("🌱 Crop Suggestions", heading_style))
        crop_sugs = data.get("crop_suggestions", [])
        if isinstance(crop_sugs, str):
            try:
                crop_sugs = json.loads(crop_sugs)
            except json.JSONDecodeError:
                crop_sugs = []

        crop_table_data = [["Rank", "Crop", "Suitability", "Explanation"]]
        for sug in crop_sugs:
            crop_table_data.append([
                str(sug.get("rank", "")),
                sug.get("crop", "N/A"),
                f"{sug.get('suitability', 'N/A')}%",
                sug.get("explanation", ""),
            ])
        elements.append(_styled_table(crop_table_data))
        elements.append(Spacer(1, 8))

        # --- Advisory Summary ---
        elements.append(Paragraph("📝 Final Advisory Summary", heading_style))
        summary = data.get("advisory_summary", "No advisory summary available.")
        elements.append(Paragraph(summary, body_style))

        # --- Footer ---
        elements.append(Spacer(1, 20))
        elements.append(HRFlowable(width="100%", thickness=1, color=GREEN_LIGHT))
        elements.append(Paragraph(
            "🌱 Soil pH Analyser | MCA Mini Project | "
            f"Report generated on {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            ParagraphStyle("Footer", parent=styles["Normal"], fontSize=8,
                           textColor=TEXT_MUTED, alignment=TA_CENTER),
        ))

        # Build PDF
        doc.build(elements)
        logger.info("PDF report generated: %s", output_path)
        return output_path

    except Exception as e:
        logger.error("Failed to generate PDF: %s", e)
        return None


def _styled_table(data: list) -> Table:
    """Create a styled Table from 2D list data."""
    table = Table(data, colWidths=None)
    style = TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), GREEN_PRIMARY),
        ("TEXTCOLOR", (0, 0), (-1, 0), HexColor("#ffffff")),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 10),
        ("FONTSIZE", (0, 1), (-1, -1), 9),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, HexColor("#c8e6c9")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [HexColor("#ffffff"), GREEN_LIGHT]),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ])
    table.setStyle(style)
    return table