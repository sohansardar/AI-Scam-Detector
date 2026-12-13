import re
from collections import Counter


SENSITIVE_DATA_VERSION = "1.0"

PATTERNS = [
    (
        "URL_CREDENTIALS",
        r"(?i)\bhttps?://[^\s/@]+@"
    ),
    (
        "PASSWORD",
        r"(?i)\b(?:password|passwd|pwd|pin)"
        r"\s*(?:is\b|[:=])\s*[^\s,;]+"
    ),
    (
        "OTP",
        r"(?i)\b(?:otp|verification code|"
        r"one.time password)"
        r"\s*(?:is\b|[:=])?\s*\d{4,8}\b"
    ),
    (
        "BANK_ACCOUNT",
        r"(?i)\b(?:bank account|account number|"
        r"a/c number)\s*(?:is\b|[:=])?"
        r"\s*\d{9,18}\b"
    ),
    (
        "CARD",
        r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)"
    ),
    (
        "AADHAAR",
        r"(?<!\d)[2-9]\d{3}[ -]?"
        r"\d{4}[ -]?\d{4}(?!\d)"
    ),
    (
        "PAN",
        r"(?i)\b[A-Z]{5}\d{4}[A-Z]\b"
    ),
    (
        "UPI",
        r"(?i)\b[a-z0-9._-]+@"
        r"(?:upi|ybl|ibl|axl|paytm|okaxis|"
        r"okhdfcbank|oksbi|okicici|"
        r"apl|sbi|icici|hdfcbank)\b"
        r"(?![\w.-])"
    ),
    (
        "EMAIL",
        r"(?i)\b[A-Z0-9._%+-]+@"
        r"[A-Z0-9.-]+\.[A-Z]{2,}\b"
    ),
    (
        "PHONE",
        r"(?<!\d)(?:\+91[ -]?)?"
        r"[6-9]\d{4}[ -]?\d{5}(?!\d)"
    )
]

COMPILED_PATTERNS = [
    (category, re.compile(pattern))
    for category, pattern in PATTERNS
]


def find_sensitive_spans(text):

    if not isinstance(text, str):
        raise TypeError("Text must be a string.")

    candidates = []

    for priority, (category, pattern) in enumerate(
        COMPILED_PATTERNS
    ):
        for match in pattern.finditer(text):

            candidates.append({
                "category": category,
                "start": match.start(),
                "end": match.end(),
                "priority": priority
            })

    candidates.sort(
        key=lambda item: (
            item["priority"],
            item["start"],
            -(item["end"] - item["start"])
        )
    )

    selected = []

    for item in candidates:

        overlaps = any(
            item["start"] < old["end"]
            and item["end"] > old["start"]
            for old in selected
        )

        if not overlaps:
            selected.append(item)

    return sorted(
        selected,
        key=lambda item: item["start"]
    )


def mask_sensitive_data(text):

    spans = find_sensitive_spans(text)

    protected = text

    for item in reversed(spans):

        replacement = (
            "[REDACTED_"
            + item["category"]
            + "]"
        )

        protected = (
            protected[:item["start"]]
            + replacement
            + protected[item["end"]:]
        )

    return protected


def analyze_sensitive_data(text):

    spans = find_sensitive_spans(text)

    counts = Counter(
        item["category"]
        for item in spans
    )

    return {
        "protection_version":
            SENSITIVE_DATA_VERSION,

        "sensitive_data_detected":
            bool(spans),

        "total_detected":
            len(spans),

        "category_counts":
            dict(counts),

        "protected_text":
            mask_sensitive_data(text),

        "raw_values_in_detection_metadata":
            False,

        "complete_detection_guaranteed":
            False,

        "detection_method":
            "pattern_based"
    }


def sanitize_for_display(value):

    if isinstance(value, str):

        return mask_sensitive_data(value)

    if isinstance(value, dict):

        return {
            key: sanitize_for_display(item)
            for key, item in value.items()
        }

    if isinstance(value, list):

        return [
            sanitize_for_display(item)
            for item in value
        ]

    if isinstance(value, tuple):

        return tuple(
            sanitize_for_display(item)
            for item in value
        )

    return value
