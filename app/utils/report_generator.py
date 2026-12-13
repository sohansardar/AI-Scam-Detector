import csv
import json

from io import BytesIO, StringIO
from datetime import datetime, timezone
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)


PROJECT_NAME = "AI Scam Detector"
DEVELOPER_NAME = "Sohan Sardar"
REPORT_VERSION = "1.0"

EXPORT_FIELDS = (
    "analysis_id",
    "timestamp_utc",
    "input_type",
    "status",
    "risk_level",
    "base_risk_score",
    "final_risk_score",
    "processing_time_seconds"
)

RISK_COLORS = {
    "LOW DETECTED RISK": "#15803D",
    "SUSPICIOUS": "#B45309",
    "HIGH RISK": "#C2410C",
    "CRITICAL RISK": "#B91C1C",
    "INSUFFICIENT EVIDENCE": "#64748B"
}


def sanitize_record(record):

    if not isinstance(record, dict):
        raise ValueError("Invalid analysis record.")

    return {
        field: record.get(field)
        for field in EXPORT_FIELDS
    }


def prepare_records(records):

    if isinstance(records, dict):
        records = [records]

    if not isinstance(records, list):
        raise ValueError("Records must be a list.")

    return [
        sanitize_record(record)
        for record in records
    ]


def format_score(value):

    if value is None:
        return "Unavailable"

    return f"{float(value):.2f}"


def safe_csv_value(value):

    if isinstance(value, str):

        if value.lstrip().startswith(
            ("=", "+", "-", "@")
        ) or value.startswith(("\t", "\r", "\n")):

            return "'" + value

    return value


def generate_csv_report(records):

    records = prepare_records(records)

    buffer = StringIO()

    writer = csv.DictWriter(
        buffer,
        fieldnames=EXPORT_FIELDS
    )

    writer.writeheader()

    for record in records:

        writer.writerow({
            key: safe_csv_value(value)
            for key, value in record.items()
        })

    return buffer.getvalue().encode("utf-8-sig")


def generate_json_report(records):

    records = prepare_records(records)

    report = {
        "project": PROJECT_NAME,
        "developer": DEVELOPER_NAME,
        "report_version": REPORT_VERSION,

        "generated_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),

        "total_records": len(records),

        "deployment_mode": "research_prototype",

        "calibrated_probability": False,
        "safety_verified": False,
        "production_ready": False,

        "raw_input_included": False,

        "limitations": [
            "Risk scores are heuristic indicators.",
            "Low detected risk does not guarantee safety.",
            "Real-world fraud accuracy is not established."
        ],

        "analysis_records": records
    }

    return json.dumps(
        report,
        indent=4,
        ensure_ascii=False,
        allow_nan=False
    ).encode("utf-8")


def generate_pdf_report(records):

    records = prepare_records(records)

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=45,
        bottomMargin=45,
        title="AI Scam Detector - Analysis Report",
        author=DEVELOPER_NAME
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="ReportTitle",
        fontName="Helvetica-Bold",
        fontSize=23,
        leading=28,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#0F172A"),
        spaceAfter=12
    ))

    styles.add(ParagraphStyle(
        name="ReportSubtitle",
        fontSize=11,
        leading=16,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#475569")
    ))

    styles.add(ParagraphStyle(
        name="TableCell",
        fontSize=9,
        leading=13,
        textColor=colors.HexColor("#0F172A")
    ))

    story = []

    story.append(Paragraph(
        PROJECT_NAME,
        styles["ReportTitle"]
    ))

    story.append(Paragraph(
        "Intelligent Fraud Detection System",
        styles["ReportSubtitle"]
    ))

    story.append(Paragraph(
        "Analysis Summary Report",
        styles["ReportSubtitle"]
    ))

    story.append(Spacer(1, 20))

    generated_at = datetime.now(
        timezone.utc
    ).strftime("%Y-%m-%d %H:%M:%S UTC")

    metadata = [
        ["Developer", DEVELOPER_NAME],
        ["Generated", generated_at],
        ["Report Version", REPORT_VERSION],
        ["Total Records", str(len(records))],
        ["System Status", "Research Prototype"]
    ]

    metadata_table = Table(
        metadata,
        colWidths=[135, 380]
    )

    metadata_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1),
         colors.HexColor("#E2E8F0")),

        ("FONTNAME", (0, 0), (0, -1),
         "Helvetica-Bold"),

        ("FONTSIZE", (0, 0), (-1, -1), 10),

        ("GRID", (0, 0), (-1, -1), 0.5,
         colors.HexColor("#CBD5E1")),

        ("TOPPADDING", (0, 0), (-1, -1), 9),

        ("BOTTOMPADDING", (0, 0), (-1, -1), 9)
    ]))

    story.append(metadata_table)
    story.append(Spacer(1, 20))

    story.append(Paragraph(
        "Analysis Results",
        styles["Heading2"]
    ))

    if not records:

        story.append(Paragraph(
            "No analysis records available.",
            styles["BodyText"]
        ))

    for index, record in enumerate(records, 1):

        story.append(Paragraph(
            f"Analysis {index}",
            styles["Heading3"]
        ))

        risk_level = str(
            record.get("risk_level") or "Unavailable"
        )

        risk_color = RISK_COLORS.get(
            risk_level, "#64748B"
        )

        processing_time = record.get(
            "processing_time_seconds"
        )

        processing_label = (
            f"{float(processing_time) * 1000:.2f} ms"
            if processing_time is not None
            else "Unavailable"
        )

        rows = [
            ["Analysis ID", record.get("analysis_id")],
            ["Timestamp", record.get("timestamp_utc")],
            ["Input Type", record.get("input_type")],
            ["Status", record.get("status")],
            ["Base Risk Score",
             format_score(record.get("base_risk_score"))],
            ["Final Risk Score",
             format_score(record.get("final_risk_score"))],
            ["Risk Classification", risk_level],
            ["Processing Time", processing_label]
        ]

        table_data = [
            [
                Paragraph(
                    escape(str(label)),
                    styles["TableCell"]
                ),
                Paragraph(
                    escape(str(value if value is not None
                               else "Unavailable")),
                    styles["TableCell"]
                )
            ]
            for label, value in rows
        ]

        table_data[6][1] = Paragraph(
            f'<font color="{risk_color}"><b>'
            f'{escape(risk_level)}</b></font>',
            styles["TableCell"]
        )

        table = Table(
            table_data,
            colWidths=[135, 380]
        )

        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (0, -1),
             colors.HexColor("#F1F5F9")),

            ("GRID", (0, 0), (-1, -1), 0.5,
             colors.HexColor("#CBD5E1")),

            ("VALIGN", (0, 0), (-1, -1), "TOP"),

            ("TOPPADDING", (0, 0), (-1, -1), 7),

            ("BOTTOMPADDING", (0, 0), (-1, -1), 7)
        ]))

        story.append(table)
        story.append(Spacer(1, 15))

    story.append(Paragraph(
        "Safety and System Limitations",
        styles["Heading2"]
    ))

    limitations = [
        "This system is a research prototype.",
        "Risk scores are heuristic indicators, not calibrated fraud probabilities.",
        "Low detected risk does not guarantee safety.",
        "No website safety verification or automatic blocking is performed.",
        "Real-world fraud detection accuracy has not been independently established.",
        "Never disclose OTPs, passwords or sensitive banking information.",
        "Verify suspicious requests through official communication channels.",
        "Original messages, raw URLs and matched evidence are excluded from this report."
    ]

    for item in limitations:

        story.append(Paragraph(
            "- " + escape(item),
            styles["BodyText"]
        ))

        story.append(Spacer(1, 5))

    def add_footer(canvas, doc):

        canvas.saveState()

        canvas.setStrokeColor(
            colors.HexColor("#CBD5E1")
        )

        canvas.line(40, 35, A4[0] - 40, 35)

        canvas.setFont("Helvetica", 8)

        canvas.setFillColor(
            colors.HexColor("#64748B")
        )

        canvas.drawString(
            40, 22,
            "AI Scam Detector | Research Prototype"
        )

        canvas.drawRightString(
            A4[0] - 40, 22,
            f"Page {doc.page}"
        )

        canvas.restoreState()

    document.build(
        story,
        onFirstPage=add_footer,
        onLaterPages=add_footer
    )

    return buffer.getvalue()


def generate_filename(extension):

    if extension not in ("pdf", "csv", "json"):
        raise ValueError("Unsupported report format.")

    timestamp = datetime.now(
        timezone.utc
    ).strftime("%Y%m%d_%H%M%S")

    return f"AI_Scam_Report_{timestamp}.{extension}"
