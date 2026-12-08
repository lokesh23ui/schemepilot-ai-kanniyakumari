from io import BytesIO
from typing import Any, Dict, List, Tuple

from pypdf import PdfReader
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def extract_pdf_text(file_bytes: bytes) -> Tuple[str, int]:
    """Extract text and page count from an uploaded PDF file."""
    reader = PdfReader(BytesIO(file_bytes))
    pages_text: List[str] = []
    for idx, page in enumerate(reader.pages, start=1):
        txt = page.extract_text() or ""
        if txt.strip():
            pages_text.append(f"[Page {idx}]\n{txt.strip()}")
    combined = "\n\n".join(pages_text).strip()
    if not combined:
        combined = "No selectable text extracted from PDF (scanned image PDF or empty pages)."
    return combined, len(reader.pages)


def build_roadmap_pdf(
    project: Dict[str, Any],
    roadmap: Dict[str, Any],
    matches: List[Dict[str, Any]],
    compliance_assessments: List[Dict[str, Any]],
) -> bytes:
    """Generate a structured Government-grade PDF report for DPR, Funding & Implementation Roadmap."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
    )
    styles = getSampleStyleSheet()
    navy = colors.HexColor("#0F2942")
    teal = colors.HexColor("#0D7377")
    muted = colors.HexColor("#475569")
    border = colors.HexColor("#CBD5E1")

    title_style = ParagraphStyle(
        "SPTitle", parent=styles["Heading1"], fontSize=17, textColor=navy, spaceAfter=4
    )
    subtitle_style = ParagraphStyle(
        "SPSubtitle", parent=styles["Normal"], fontSize=9.5, textColor=teal, spaceAfter=10
    )
    h2_style = ParagraphStyle(
        "SPH2", parent=styles["Heading2"], fontSize=12, textColor=navy, spaceBefore=10, spaceAfter=6
    )
    body_style = ParagraphStyle(
        "SPBody", parent=styles["Normal"], fontSize=9, textColor=colors.HexColor("#1E293B"), leading=13
    )
    small_style = ParagraphStyle(
        "SPSmall", parent=styles["Normal"], fontSize=8, textColor=muted, leading=11
    )

    story: List[Any] = []
    story.append(Paragraph("SchemePilot AI — Project Funding & Implementation Roadmap Report", title_style))
    story.append(Paragraph("From Development Intent to Verified Government Funding | KKH-26 Decision Support", subtitle_style))

    # Project Overview Table
    story.append(Paragraph("1. Project Overview", h2_style))
    overview_rows = [
        ["Project Title", project.get("title", "-")],
        ["Location / Jurisdiction", f"{project.get('location', '-')} ({project.get('panchayat_or_ulb', '-')}, {project.get('district', '-')})"],
        ["Sector", project.get("sector", "-")],
        ["Estimated Budget", f"INR {project.get('estimated_budget_inr', 0):,.0f}"],
        ["Target Timeline", f"{project.get('timeline_months', 12)} months"],
        ["Intended Beneficiaries", project.get("beneficiaries", "-")],
        ["Development Objective", project.get("objective", "-")],
    ]
    t_overview = Table([[Paragraph(f"<b>{k}</b>", body_style), Paragraph(str(v), body_style)] for k, v in overview_rows], colWidths=[45 * mm, 125 * mm])
    t_overview.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, border),
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#F8FAFC")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(t_overview)

    # Recommended Schemes & Funding Convergence
    story.append(Paragraph("2. Recommended Schemes & Funding Convergence", h2_style))
    if matches:
        match_header = [
            Paragraph("<b>Scheme Name</b>", small_style),
            Paragraph("<b>Level</b>", small_style),
            Paragraph("<b>Score</b>", small_style),
            Paragraph("<b>Eligibility</b>", small_style),
            Paragraph("<b>Indicative Share</b>", small_style),
        ]
        match_rows = [match_header]
        for m in matches[:6]:
            match_rows.append([
                Paragraph(f"{m.get('scheme_name', '')} ({m.get('scheme_code', '')})", small_style),
                Paragraph(str(m.get("government_level", "")), small_style),
                Paragraph(f"{m.get('relevance_score', 0):.0f}%", small_style),
                Paragraph(str(m.get("eligibility_status", "")), small_style),
                Paragraph(f"INR {m.get('recommended_share_inr', 0):,.0f}", small_style),
            ])
        t_matches = Table(match_rows, colWidths=[68 * mm, 24 * mm, 18 * mm, 30 * mm, 30 * mm])
        t_matches.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.5, border),
            ("BACKGROUND", (0, 0), (-1, 0), navy),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("PADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(t_matches)
    else:
        story.append(Paragraph("No scheme matches recorded yet.", body_style))

    # 9-Step Implementation Roadmap
    story.append(Paragraph("3. Structured DPR & Implementation Roadmap", h2_style))
    tasks = roadmap.get("tasks", [])
    if tasks:
        task_header = [
            Paragraph("<b>Step</b>", small_style),
            Paragraph("<b>Phase & Required Action</b>", small_style),
            Paragraph("<b>Responsible Authority</b>", small_style),
            Paragraph("<b>Required Documents</b>", small_style),
            Paragraph("<b>Status</b>", small_style),
        ]
        task_rows = [task_header]
        for t in tasks:
            docs_str = ", ".join(t.get("required_documents", []))
            task_rows.append([
                Paragraph(str(t.get("step_number", "")), small_style),
                Paragraph(f"<b>{t.get('phase_name', '')}</b><br/>{t.get('required_action', '')}", small_style),
                Paragraph(str(t.get("responsible_authority", "")), small_style),
                Paragraph(docs_str, small_style),
                Paragraph(str(t.get("status", "")), small_style),
            ])
        t_tasks = Table(task_rows, colWidths=[12 * mm, 68 * mm, 38 * mm, 34 * mm, 18 * mm])
        t_tasks.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.5, border),
            ("BACKGROUND", (0, 0), (-1, 0), teal),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("PADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(t_tasks)

    # Compliance Summary
    if compliance_assessments:
        story.append(Paragraph("4. Compliance Verification Summary", h2_style))
        for ca in compliance_assessments[:3]:
            story.append(
                Paragraph(
                    f"<b>{ca.get('scheme_name', 'Scheme')}</b> — Overall Status: <b>{ca.get('overall_status', '')}</b>. {ca.get('summary', '')}",
                    body_style,
                )
            )
            story.append(Spacer(1, 3))

    story.append(Spacer(1, 8))
    story.append(
        Paragraph(
            "<b>Statutory Notice:</b> Generated by SchemePilot AI for government planning and decision support. "
            "All funding allocations, convergence structures, and eligibility determinations remain subject to "
            "verification of current Government Orders (G.O.s) and final sanction by the competent Government authority.",
            small_style,
        )
    )

    doc.build(story)
    return buffer.getvalue()
