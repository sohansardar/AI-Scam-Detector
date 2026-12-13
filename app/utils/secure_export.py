import math

from datetime import datetime
from uuid import UUID

from utils.privacy_manager import load_privacy_config

from utils.consent_manager import (
    require_consent,
    consume_export_consent
)

from utils.history_privacy import (
    is_history_enabled
)

from utils.report_generator import (
    generate_pdf_report,
    generate_csv_report,
    generate_json_report
)


SECURE_EXPORT_VERSION = "1.0"

ALLOWED_INPUT_TYPES = {
    "SMS",
    "Email",
    "WhatsApp",
    "Job Offer",
    "URL",
    "General Message"
}

ALLOWED_RISK_LEVELS = {
    "LOW",
    "SUSPICIOUS",
    "HIGH",
    "CRITICAL",
    "INSUFFICIENT_EVIDENCE",
    "INSUFFICIENT EVIDENCE"
}

ALLOWED_FIELDS = (
    "analysis_id",
    "timestamp_utc",
    "input_type",
    "status",
    "risk_level",
    "base_risk_score",
    "final_risk_score",
    "processing_time_seconds"
)


def validate_score(value):

    if value is None:
        return None

    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or not 0 <= value <= 100
    ):
        raise ValueError("Invalid risk score.")

    return float(value)


def validate_metadata(record):

    if not isinstance(record, dict):
        raise TypeError("Invalid history record.")

    analysis_id = str(
        UUID(str(record["analysis_id"]))
    )

    timestamp = datetime.fromisoformat(
        record["timestamp_utc"].replace(
            "Z", "+00:00"
        )
    )

    if timestamp.tzinfo is None:
        raise ValueError(
            "Timestamp must include timezone."
        )

    input_type = record["input_type"]

    if input_type not in ALLOWED_INPUT_TYPES:
        raise ValueError("Invalid input type.")

    raw_risk_level = record["risk_level"]

    risk_level_mapping = {
        "LOW DETECTED RISK": "LOW",
        "LOW": "LOW",
        "SUSPICIOUS": "SUSPICIOUS",
        "HIGH RISK": "HIGH",
        "HIGH": "HIGH",
        "CRITICAL RISK": "CRITICAL",
        "CRITICAL": "CRITICAL",
        "INSUFFICIENT EVIDENCE":
            "INSUFFICIENT_EVIDENCE",
        "INSUFFICIENT_EVIDENCE":
            "INSUFFICIENT_EVIDENCE"
    }

    if (
        not isinstance(raw_risk_level, str)
        or raw_risk_level not in risk_level_mapping
    ):
        raise ValueError("Invalid risk level.")

    risk_level = risk_level_mapping[raw_risk_level]

    if risk_level not in ALLOWED_RISK_LEVELS:
        raise ValueError("Invalid risk level.")

    base_score = validate_score(
        record["base_risk_score"]
    )

    final_score = validate_score(
        record["final_risk_score"]
    )

    duration = record["processing_time_seconds"]

    if (
        isinstance(duration, bool)
        or not isinstance(duration, (int, float))
        or not math.isfinite(duration)
        or duration < 0
    ):
        raise ValueError(
            "Invalid processing duration."
        )

    insufficient = risk_level in {
        "INSUFFICIENT_EVIDENCE",
        "INSUFFICIENT EVIDENCE"
    }

    if insufficient:

        if final_score is not None:
            raise ValueError(
                "Unexpected insufficient evidence score."
            )

        status = "INSUFFICIENT_EVIDENCE"

    else:

        if final_score is None:
            raise ValueError("Missing risk score.")

        if final_score >= 80:
            expected_level = "CRITICAL"
        elif final_score >= 60:
            expected_level = "HIGH"
        elif final_score >= 30:
            expected_level = "SUSPICIOUS"
        else:
            expected_level = "LOW"

        if risk_level != expected_level:
            raise ValueError(
                "Inconsistent risk classification."
            )

        status = "COMPLETED"

    return {
        "analysis_id": analysis_id,
        "timestamp_utc": timestamp.isoformat(),
        "input_type": input_type,
        "status": status,
        "risk_level": risk_level,
        "base_risk_score": base_score,
        "final_risk_score": final_score,
        "processing_time_seconds": float(duration)
    }


def prepare_secure_records(records):

    config = load_privacy_config()

    if not isinstance(records, list):
        raise TypeError("Records must be a list.")

    if not records:
        raise ValueError("No records available.")

    maximum = config["data_storage"][
        "maximum_history_records"
    ]

    if len(records) > maximum:
        raise ValueError("History limit exceeded.")

    return [
        validate_metadata(record)
        for record in records
    ]


def generate_secure_export(records, file_format):

    config = load_privacy_config()

    policy = config["report_export"]

    if policy.get("enabled") is not True:
        raise PermissionError("Export disabled.")

    if not is_history_enabled():
        raise PermissionError(
            "History consent is required."
        )

    require_consent("export")

    if not isinstance(file_format, str):
        raise TypeError("Invalid export format.")

    file_format = file_format.strip().upper()

    if file_format not in policy["allowed_formats"]:
        raise ValueError("Unsupported export format.")

    protected_records = prepare_secure_records(
        records
    )

    generators = {
        "PDF": generate_pdf_report,
        "CSV": generate_csv_report,
        "JSON": generate_json_report
    }

    mime_types = {
        "PDF": "application/pdf",
        "CSV": "text/csv",
        "JSON": "application/json"
    }

    # Consume authorization before generating data.
    consume_export_consent()

    content = generators[file_format](
        protected_records
    )

    if isinstance(content, str):
        content = content.encode("utf-8")

    if not isinstance(content, bytes) or not content:
        raise ValueError("Invalid report content.")

    return {
        "version": SECURE_EXPORT_VERSION,
        "format": file_format,
        "content": content,
        "mime_type": mime_types[file_format],
        "filename": (
            "AI_Scam_Detector_Report."
            + file_format.lower()
        ),
        "record_count": len(protected_records),
        "metadata_only": True,
        "consent_consumed": True,
        "automatic_disk_storage": False,
        "production_ready": False
    }
