from copy import deepcopy

from utils.privacy_manager import (
    load_privacy_config
)

from utils.sensitive_data import (
    analyze_sensitive_data,
    sanitize_for_display
)


DISPLAY_PRIVACY_VERSION = "1.0"


def protect_analysis_result(result, original_message):

    load_privacy_config()

    if not isinstance(result, dict):
        raise ValueError("Invalid analysis result.")

    if not isinstance(original_message, str):
        raise ValueError("Invalid original message.")

    detection = analyze_sensitive_data(
        original_message
    )

    protected = sanitize_for_display(
        deepcopy(result)
    )

    # Evidence fragments may contain secrets
    # that pattern matching cannot recognize.

    text = protected.get("text_explanation")

    if isinstance(text, dict):

        for field in (
            "spam_supporting_features",
            "ham_supporting_features"
        ):
            text[field] = []

    for rule in protected.get(
        "rule_explanations", []
    ):
        if isinstance(rule, dict):
            rule["matched_evidence"] = (
                "[WITHHELD_FOR_PRIVACY]"
            )

    # Do not display raw URL paths or credentials.

    for item in protected.get(
        "url_explanations", []
    ):
        if isinstance(item, dict):

            item.pop("url", None)
            item.pop("raw_url", None)

            if "domain" in item:
                item["domain"] = (
                    "[WITHHELD_FOR_PRIVACY]"
                )

    for item in protected.get(
        "url_warnings", []
    ):
        if isinstance(item, dict):

            item.pop("url", None)
            item.pop("raw_url", None)

            if "domain" in item:
                item["domain"] = (
                    "[WITHHELD_FOR_PRIVACY]"
                )

    protected["privacy_protection"] = {
        "version": DISPLAY_PRIVACY_VERSION,

        "sensitive_data_detected":
            detection["sensitive_data_detected"],

        "total_detected":
            detection["total_detected"],

        "category_counts":
            detection["category_counts"],

        "display_masking_applied": True,

        "raw_evidence_withheld": True,

        "original_message_in_result": False,

        "complete_detection_guaranteed": False
    }

    for key in (
        "original_message",
        "raw_input",
        "input_text",
        "raw_url",
        "protected_text"
    ):
        protected.pop(key, None)

    return protected
