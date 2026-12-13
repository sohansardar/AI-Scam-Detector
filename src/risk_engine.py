
import json
import re
import math

from pathlib import Path
from functools import lru_cache

from text_analyzer import analyze_text
from url_analyzer import analyze_urls
from rule_engine import analyze_rules
from url_detector import extract_urls


BASE_DIR = Path(__file__).resolve().parent.parent

CONFIG_PATH = BASE_DIR / "config/risk_config.json"


@lru_cache(maxsize=1)
def load_config():

    return json.loads(
        CONFIG_PATH.read_text()
    )


# Risk classification

def classify_risk(score):

    if score is None:
        return "INSUFFICIENT EVIDENCE"

    thresholds = load_config()["risk_thresholds"]

    if score >= thresholds["critical_risk"]:
        return "CRITICAL RISK"

    if score >= thresholds["high_risk"]:
        return "HIGH RISK"

    if score >= thresholds["suspicious"]:
        return "SUSPICIOUS"

    return "LOW DETECTED RISK"


# Remove URLs from message text

def remove_urls(text):

    for url in extract_urls(text):

        text = text.replace(url, " ")

    return text.strip()


# Limited negation handling

def remove_negated_requests(text):

    pattern = (
        r"\b(?:never|do not|don't|must not)"
        r"\s+(?:share|send|provide|enter|submit|tell)"
        r"\s+(?:me\s+|us\s+)?(?:your\s+)?"
        r"(?:otp|password|pin|cvv|"
        r"verification code|one.time password|"
        r"bank details|card details)\b"
    )

    cleaned_text, count = re.subn(
        pattern,
        " ",
        text,
        flags=re.IGNORECASE
    )

    return cleaned_text, count


# Calculate weighted risk score

def calculate_weighted_score(scores):

    weights = load_config()["risk_weights"]

    available = {}

    for name, score in scores.items():

        if score is not None:

            score = float(score)

            if not math.isfinite(score):
                raise ValueError("Invalid score")

            if not 0 <= score <= 100:
                raise ValueError("Score out of range")

            available[name] = score

    if not available:

        return None, {}

    total_weight = sum(
        weights[name]
        for name in available
    )

    if total_weight <= 0:
        return None, {}

    normalized_weights = {

        name: weights[name] / total_weight

        for name in available

    }

    score = sum(

        available[name] * normalized_weights[name]

        for name in available

    )

    return round(score, 2), normalized_weights


# Priority warning adjustment

def apply_priority_rules(score, detected_rules):

    if score is None:
        return None, []

    rule_names = {

        item["rule"]
        for item in detected_rules

    }

    adjustments = []

    def apply_floor(minimum, reason):

        nonlocal score

        previous_score = score

        score = max(score, minimum)

        if score > previous_score:

            adjustments.append({

                "reason": reason,

                "previous_score": previous_score,

                "adjusted_score": score

            })


    if "job_offer_payment" in rule_names:

        apply_floor(
            60,
            "Job offer involving advance payment"
        )


    if "otp_request" in rule_names:

        apply_floor(
            60,
            "Possible OTP disclosure request"
        )


    if (
        "credential_request" in rule_names
        and "otp_request" in rule_names
    ):

        apply_floor(
            80,
            "Combined credential and OTP request"
        )


    if (
        "account_threat" in rule_names
        and "credential_request" in rule_names
    ):

        apply_floor(
            70,
            "Account threat with verification request"
        )


    return round(min(100, score), 2), adjustments


# Main combined risk engine

def analyze_risk(text):

    if not isinstance(text, str):

        raise TypeError("Input must be a string")

    text = text.strip()

    if not text:

        return {

            "status": "no_input",

            "final_risk_score": None,

            "risk_level": "INSUFFICIENT EVIDENCE"

        }


    # Separate message text and URLs

    message_text = remove_urls(text)


    # Text model analysis

    text_result = analyze_text(message_text)


    # URL model analysis

    url_result = analyze_urls(text)


    # Remove explicitly negated requests

    rule_text, negation_count = (
        remove_negated_requests(message_text)
    )


    # Analyze message rules without URL duplication

    rule_result = analyze_rules(rule_text)

    detected_rules = rule_result.get(
        "detected_rules", []
    )


    # Use rule score only when text evidence exists

    rule_score = rule_result.get(
        "rule_risk_score"
    )

    if (
        text_result.get("text_risk_score") is None
        and not detected_rules
    ):

        rule_score = None


    # Collect available component scores

    component_scores = {

        "text_analysis":
            text_result.get("text_risk_score"),

        "url_analysis":
            url_result.get("url_risk_score"),

        "rule_based_analysis":
            rule_score

    }


    # Weighted base risk score

    base_score, normalized_weights = (
        calculate_weighted_score(
            component_scores
        )
    )


    # Apply priority warning rules

    final_score, adjustments = (
        apply_priority_rules(
            base_score,
            detected_rules
        )
    )


    # Generate risk classification

    risk_level = classify_risk(final_score)


    # Generate result

    return {

        "status": (
            "completed"
            if final_score is not None
            else "insufficient_evidence"
        ),

        "risk_engine_version": "1.0",

        "component_scores": component_scores,

        "normalized_weights": normalized_weights,

        "base_risk_score": base_score,

        "final_risk_score": final_score,

        "risk_level": risk_level,

        "priority_adjustments": adjustments,

        "negated_requests_removed":
            negation_count,

        "url_rule_double_counting_removed": True,

        "text_analysis": text_result,

        "url_analysis": url_result,

        "rule_analysis": rule_result,

        "score_type": "heuristic_risk_index",

        "calibrated_probability": False,

        "website_visited": False,

        "safety_verified": False,

        "automatic_blocking": False,

        "limitations": [

            "Research prototype only.",

            "SMS spam classification is not "
            "fraud verification.",

            "URL model may produce false positives "
            "and false negatives.",

            "Risk weights and priority thresholds "
            "are not independently validated.",

            "Negation handling is limited to "
            "explicit English patterns.",

            "Low detected risk does not "
            "guarantee safety."

        ]

    }


# Interactive command-line testing

if __name__ == "__main__":

    print("\n===== COMBINED RISK ENGINE =====")

    print("Version: 1.0")

    print("Mode: Research Prototype")

    print("Type 'exit' to stop.")

    while True:

        text = input("\nEnter Message or URL: ")

        if text.strip().lower() == "exit":

            print("\nRisk Engine Stopped.")

            break

        try:

            result = analyze_risk(text)

            print("\n===== FINAL RISK ANALYSIS =====")

            print(
                json.dumps(
                    result,
                    indent=4,
                    ensure_ascii=False
                )
            )

        except Exception as error:

            print("Analysis Error:", error)
