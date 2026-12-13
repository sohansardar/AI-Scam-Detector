import math

from utils.privacy_manager import (
    load_privacy_config
)


URL_SAFETY_VERSION = "1.0"


def validate_url_score(value):

    if isinstance(value, bool):
        return None

    if not isinstance(value, (int, float)):
        return None

    if not math.isfinite(value):
        return None

    if not 0 <= value <= 100:
        return None

    return float(value)


def classify_url_risk(score):

    score = validate_url_score(score)

    if score is None:
        return "UNAVAILABLE"

    if score >= 80:
        return "CRITICAL"

    if score >= 60:
        return "HIGH"

    if score >= 30:
        return "SUSPICIOUS"

    return "LOW"


def build_url_safety_report(result):

    if not isinstance(result, dict):
        raise TypeError("Invalid analysis result.")

    config = load_privacy_config()

    threshold = config["url_safety"][
        "elevated_url_warning_threshold"
    ]

    combined_score = validate_url_score(
        result.get("final_risk_score")
    )

    explanations = result.get(
        "url_explanations", []
    )

    records = []
    warnings = []

    for index, item in enumerate(
        explanations, 1
    ):

        if not isinstance(item, dict):
            item = {}

        score = validate_url_score(
            item.get("combined_url_score")
        )

        level = classify_url_risk(score)

        elevated = (
            score is not None
            and score >= threshold
        )

        record = {
            "url_reference": f"URL {index}",
            "risk_score": score,
            "risk_level": level,
            "elevated_warning": elevated
        }

        records.append(record)

        if elevated:
            warnings.append(record.copy())

    # Preserve existing backend warnings,
    # including when explanation data is missing.

    backend_warnings = result.get(
        "url_warnings", []
    )

    unmatched = [
        item["risk_score"]
        for item in warnings
    ]

    for item in backend_warnings:

        if not isinstance(item, dict):
            continue

        score = validate_url_score(
            item.get("url_risk_score")
        )

        if score is None or score < threshold:
            continue

        if score in unmatched:
            unmatched.remove(score)
            continue

        warnings.append({
            "url_reference":
                "Additional backend warning",
            "risk_score": score,
            "risk_level":
                classify_url_risk(score),
            "elevated_warning": True
        })

    scores = [
        item["risk_score"]
        for item in records + warnings
        if item["risk_score"] is not None
    ]

    maximum_score = (
        max(scores) if scores else None
    )

    independent_warning = bool(warnings)

    lower_combined_risk = (
        independent_warning
        and combined_score is not None
        and combined_score < threshold
    )

    if independent_warning:
        status = "ELEVATED_URL_RISK"

    elif not records and not backend_warnings:
        status = "NO_URL_EVIDENCE"

    elif (
        maximum_score is None
        or any(
            item["risk_score"] is None
            for item in records
        )
    ):
        status = "URL_ASSESSMENT_INCOMPLETE"

    else:
        status = "NO_ELEVATED_WARNING"

    return {
        "version": URL_SAFETY_VERSION,
        "status": status,

        "url_count": len(records),

        "warning_count": len(warnings),

        "combined_risk_score":
            combined_score,

        "maximum_url_risk_score":
            maximum_score,

        "warning_threshold": threshold,

        "independent_warning":
            independent_warning,

        "lower_combined_risk":
            lower_combined_risk,

        "url_records": records,

        "warnings": warnings,

        "raw_urls_in_report": False,

        "website_visited": False,

        "automatic_url_opening": False,

        "automatic_blocking": False,

        "safety_verified": False,

        "calibrated_probability": False,

        "disclaimer": (
            "URL risk scores are heuristic indicators. "
            "A low score does not establish that "
            "a website is safe."
        )
    }
