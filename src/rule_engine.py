
import re
import json
import unicodedata

from pathlib import Path
from functools import lru_cache

from url_detector import extract_urls, analyze_url


BASE_DIR = Path(__file__).resolve().parent.parent

CONFIG_PATH = BASE_DIR / "config/risk_config.json"


# Load risk configuration

@lru_cache(maxsize=1)
def load_rule_weights():

    config = json.loads(
        CONFIG_PATH.read_text()
    )

    return config["rule_weights"]


# Detection patterns

RULE_PATTERNS = {

    "urgency": [
        r"\bimmediately\b",
        r"\burgent(?:ly)?\b",
        r"\bact now\b",
        r"\bclaim now\b",
        r"\blast chance\b",
        r"\bwithin \d+ (?:hours?|minutes?)\b",
        r"\blimited time\b"
    ],

    "financial_request": [
        r"\bpay\s+(?:rs\.?|inr|₹)?\s*\d+",
        r"\b(?:send|transfer|deposit)\s+money\b",
        r"\badvance payment\b",
        r"\bregistration fee\b",
        r"\bprocessing fee\b",
        r"\bsecurity deposit\b",
        r"\bpayment required\b"
    ],

    "credential_request": [
        r"\b(?:share|send|provide|enter|submit)"
        r"\s+(?:your\s+)?"
        r"(?:password|pin|cvv|bank details|card details)\b",

        r"\bverify\s+(?:your\s+)?"
        r"(?:account|bank account|identity)\b"
    ],

    "otp_request": [
        r"\b(?:share|send|provide|enter|submit|tell)"
        r"\s+(?:me\s+|us\s+)?(?:your\s+)?"
        r"(?:otp|one.time password|verification code)\b",

        r"\b(?:otp|verification code)"
        r"\s+(?:required|needed)\b"
    ],

    "prize_or_reward": [
        r"\b(?:you have|you've) won\b",
        r"\bfree cash\b",
        r"\bcash prize\b",
        r"\bclaim\s+(?:your\s+)?reward\b",
        r"\blottery winner\b",
        r"\bguaranteed reward\b"
    ],

    "account_threat": [
        r"\baccount\s+(?:will be|is|has been)"
        r"\s+(?:blocked|suspended|closed|deactivated)\b",

        r"\bkyc\s+(?:expired|pending)\b",
        r"\baccount termination\b"
    ],

    "impersonation_indicator": [
        r"\bthis is\s+(?:your\s+)?bank\b",
        r"\bfrom\s+(?:the\s+)?"
        r"(?:police|income tax department)\b",

        r"\bgovernment official\b",
        r"\bcustomer care executive\b",
        r"\bbank officer\b"
    ]
}


RULE_DESCRIPTIONS = {

    "urgency":
        "Pressure to act quickly",

    "financial_request":
        "Request for money or advance payment",

    "credential_request":
        "Request for credentials or account verification",

    "otp_request":
        "Request involving OTP or verification code",

    "prize_or_reward":
        "Prize, lottery or reward offer",

    "account_threat":
        "Threat involving account suspension",

    "suspicious_link":
        "URL contains structural warning indicators",

    "job_offer_payment":
        "Job offer involving payment or fees",

    "impersonation_indicator":
        "Possible authority or organization impersonation"
}


# Normalize input text

def normalize_text(text):

    text = unicodedata.normalize(
        "NFKC", text
    )

    text = text.lower()

    text = re.sub(
        r"\s+", " ", text
    )

    return text.strip()


# Find pattern matches

def find_matches(text, patterns):

    matches = []

    for pattern in patterns:

        for match in re.finditer(pattern, text):

            matches.append(match.group())

    return list(dict.fromkeys(matches))


# Main rule-based analysis function

def analyze_rules(text):

    if not isinstance(text, str):

        raise TypeError(
            "Input must be a string"
        )

    normalized = normalize_text(text)

    if not normalized:

        return {
            "status": "no_input",
            "rule_risk_score": None,
            "detected_rules": [],
            "rule_count": 0
        }

    weights = load_rule_weights()

    detected_rules = []


    def add_rule(rule_name, evidence):

        detected_rules.append({

            "rule": rule_name,

            "description":
                RULE_DESCRIPTIONS[rule_name],

            "weight": weights[rule_name],

            "evidence": evidence

        })


    # General text rules

    for rule_name, patterns in RULE_PATTERNS.items():

        matches = find_matches(
            normalized, patterns
        )

        if matches:

            add_rule(
                rule_name, matches
            )


    # Job offer and payment combination

    job_patterns = [

        r"\bjob\b",
        r"\bwork from home\b",
        r"\bjob offer\b",
        r"\brecruitment\b",
        r"\bemployment\b",
        r"\bselected for\b"

    ]

    job_matches = find_matches(
        normalized, job_patterns
    )

    payment_matches = find_matches(

        normalized,

        RULE_PATTERNS["financial_request"]

    )

    if job_matches and payment_matches:

        add_rule(

            "job_offer_payment",

            job_matches + payment_matches

        )


    # Suspicious URL detection

    urls = list(
        dict.fromkeys(extract_urls(text))
    )

    suspicious_url_evidence = []

    for url in urls:

        result = analyze_url(url)

        if result.get("risk_score", 0) >= 30:

            suspicious_url_evidence.extend(

                result.get("reasons", [])

            )

    if suspicious_url_evidence:

        add_rule(

            "suspicious_link",

            list(dict.fromkeys(
                suspicious_url_evidence
            ))

        )


    # Calculate final rule score

    raw_score = sum(

        rule["weight"]
        for rule in detected_rules

    )

    final_score = min(
        100, max(0, raw_score)
    )

    return {

        "status": "completed",

        "rule_risk_score": final_score,

        "raw_rule_score": raw_score,

        "rule_count": len(detected_rules),

        "detected_rules": detected_rules,

        "score_type": "heuristic_index",

        "website_visited": False,

        "limitations": (
            "Pattern-based warning indicators only. "
            "Context, negation and unfamiliar languages "
            "may cause incorrect results. "
            "Does not confirm fraud or safety."
        )

    }


# Interactive testing

if __name__ == "__main__":

    print("\n===== RULE-BASED DETECTION ENGINE =====")

    print("Mode: Offline Pattern Analysis")
    print("Type 'exit' to stop.")

    while True:

        text = input("\nEnter Message: ")

        if text.strip().lower() == "exit":

            print("\nRule Engine Stopped.")
            break

        try:

            result = analyze_rules(text)

            print("\n===== RULE ANALYSIS RESULT =====")

            print(

                json.dumps(
                    result,
                    indent=4,
                    ensure_ascii=False
                )

            )

        except Exception as error:

            print("Analysis Error:", error)
