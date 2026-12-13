
import sys
import json
import math
import time
import hashlib

from pathlib import Path
from uuid import UUID


# ==========================================
# PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]

SRC_DIR = BASE_DIR / "src"
MODEL_DIR = BASE_DIR / "models"
CONFIG_DIR = BASE_DIR / "config"

REPORT_DIR = (
    BASE_DIR
    / "reports/risk_analysis/final_evaluation"
)


# ==========================================
# CONNECT AI ENGINE
# ==========================================

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from scam_detector import detect_scam


# ==========================================
# APPLICATION CONFIGURATION
# ==========================================

INPUT_TYPES = [
    "SMS",
    "Email",
    "WhatsApp",
    "Job Offer",
    "URL",
    "General Message"
]

MAX_INPUT_LENGTH = 20000

RISK_LEVELS = {
    "LOW DETECTED RISK",
    "SUSPICIOUS",
    "HIGH RISK",
    "CRITICAL RISK",
    "INSUFFICIENT EVIDENCE"
}


# ==========================================
# BACKEND HEALTH CHECK
# ==========================================

def check_backend():

    required_files = [
        SRC_DIR / "scam_detector.py",
        SRC_DIR / "risk_engine.py",
        SRC_DIR / "explainable_ai.py",
        SRC_DIR / "text_analyzer.py",
        SRC_DIR / "url_analyzer.py",
        SRC_DIR / "rule_engine.py",
        SRC_DIR / "url_features.py",
        SRC_DIR / "url_detector.py",
        MODEL_DIR / "best_model.pkl",
        MODEL_DIR / "tfidf_vectorizer.pkl",
        MODEL_DIR / "phishing_url_model_v2.pkl",
        MODEL_DIR / "url_model_config.json",
        CONFIG_DIR / "risk_config.json"
    ]

    missing_files = [
        str(path.relative_to(BASE_DIR))
        for path in required_files
        if not path.is_file()
    ]

    return {
        "backend_connected": True,
        "required_files": len(required_files),
        "missing_files": missing_files,
        "files_available": not missing_files,
        "status": (
            "READY"
            if not missing_files
            else "NOT_READY"
        ),
        "deployment_mode": "research_prototype",
        "production_ready": False
    }


# ==========================================
# URL MODEL INTEGRITY VERIFICATION
# ==========================================

def verify_model_integrity():

    config_path = (
        MODEL_DIR / "url_model_config.json"
    )

    config = json.loads(
        config_path.read_text(encoding="utf-8")
    )

    model_path = (
        BASE_DIR / config["active_url_model"]
    ).resolve()

    expected_path = (
        MODEL_DIR / "phishing_url_model_v2.pkl"
    ).resolve()

    if model_path != expected_path:
        raise RuntimeError(
            "Unexpected active URL model."
        )

    if not model_path.is_file():
        raise FileNotFoundError(
            "URL model file missing."
        )

    expected_hash = config["model_sha256"]

    actual_hash = hashlib.sha256(
        model_path.read_bytes()
    ).hexdigest()

    verified = actual_hash == expected_hash

    return {
        "model_version": config["model_version"],
        "model_file": model_path.name,
        "checksum_verified": verified,
        "status": (
            "PASSED" if verified else "FAILED"
        )
    }


# ==========================================
# LOAD PERFORMANCE REPORT
# ==========================================

def load_performance_report():

    report_path = (
        REPORT_DIR / "final_risk_evaluation.json"
    )

    if not report_path.is_file():
        raise FileNotFoundError(
            "Final evaluation report missing."
        )

    return json.loads(
        report_path.read_text(encoding="utf-8")
    )


# ==========================================
# INPUT VALIDATION
# ==========================================

def validate_input(message, input_type):

    if not isinstance(message, str):
        raise TypeError("Input must be text.")

    message = message.strip()

    if not message:
        raise ValueError(
            "Please enter a message."
        )

    if len(message) > MAX_INPUT_LENGTH:
        raise ValueError(
            "Maximum input length exceeded."
        )

    if input_type not in INPUT_TYPES:
        raise ValueError("Invalid input type.")

    return message


# ==========================================
# AI OUTPUT VALIDATION
# ==========================================

def validate_result(result):

    if not isinstance(result, dict):
        raise TypeError(
            "Invalid backend response."
        )

    required_fields = [
        "analysis_id",
        "status",
        "input_type",
        "risk_level",
        "final_risk_score",
        "summary",
        "component_contributions",
        "text_explanation",
        "url_explanations",
        "url_warnings",
        "rule_explanations",
        "safety_recommendations",
        "processing_time_seconds"
    ]

    missing_fields = [
        field for field in required_fields
        if field not in result
    ]

    if missing_fields:
        raise RuntimeError(
            "Backend response fields missing."
        )

    UUID(result["analysis_id"])

    score = result["final_risk_score"]
    level = result["risk_level"]

    if level not in RISK_LEVELS:
        raise ValueError("Invalid risk level.")

    if score is None:

        if level != "INSUFFICIENT EVIDENCE":
            raise ValueError(
                "Invalid missing-score classification."
            )

    else:

        if (
            isinstance(score, bool)
            or not isinstance(score, (int, float))
            or not math.isfinite(score)
            or not 0 <= score <= 100
        ):
            raise ValueError("Invalid risk score.")

        if score >= 80:
            expected_level = "CRITICAL RISK"
        elif score >= 60:
            expected_level = "HIGH RISK"
        elif score >= 30:
            expected_level = "SUSPICIOUS"
        else:
            expected_level = "LOW DETECTED RISK"

        if level != expected_level:
            raise ValueError(
                "Risk score and level mismatch."
            )

    safety_flags = [
        "calibrated_probability",
        "safety_verified",
        "website_visited",
        "automatic_blocking",
        "input_saved_to_disk",
        "production_ready"
    ]

    for flag in safety_flags:

        if result.get(flag) is not False:
            raise RuntimeError(
                f"Unexpected safety flag: {flag}"
            )

    json.dumps(result, allow_nan=False)

    return True


# ==========================================
# ADVANCED AI ANALYSIS
# ==========================================

def analyze_message(message, input_type):

    message = validate_input(
        message,
        input_type
    )

    health = check_backend()

    if not health["files_available"]:
        raise RuntimeError(
            "Required backend files missing."
        )

    integrity = verify_model_integrity()

    if not integrity["checksum_verified"]:
        raise RuntimeError(
            "URL model integrity check failed."
        )

    start_time = time.perf_counter()

    result = detect_scam(
        message,
        input_type=input_type
    )

    validate_result(result)

    result["backend_diagnostics"] = {
        "input_validation": "PASSED",
        "output_validation": "PASSED",
        "url_model_integrity": "PASSED",
        "backend_version": "1.1",
        "execution_status": "SUCCESS",
        "backend_processing_time_ms": round(
            (time.perf_counter() - start_time)
            * 1000,
            4
        )
    }

    return result


# ==========================================
# BACKEND DIAGNOSTIC TEST
# ==========================================

if __name__ == "__main__":

    print("\n===== ADVANCED BACKEND TEST =====")

    health = check_backend()

    print(json.dumps(health, indent=4))

    if not health["files_available"]:
        raise SystemExit(1)

    integrity = verify_model_integrity()

    print("\n===== MODEL INTEGRITY =====")

    print(json.dumps(integrity, indent=4))

    if not integrity["checksum_verified"]:
        raise SystemExit(1)

    test_cases = [
        (
            "SMS",
            "Please attend the college meeting tomorrow."
        ),
        (
            "Email",
            "Congratulations! You have won a cash prize."
        ),
        (
            "WhatsApp",
            "This is your bank officer. Send your OTP."
        ),
        (
            "Job Offer",
            "You have been selected for a job. "
            "Pay Rs 1500 as a registration fee."
        ),
        (
            "URL",
            "http://192.0.2.10/login/verify/otp"
        ),
        (
            "General Message",
            "Your account will be suspended. "
            "Provide your password immediately."
        )
    ]

    passed = 0

    for input_type, message in test_cases:

        result = analyze_message(
            message,
            input_type
        )

        print(f"\nInput Type: {input_type}")
        print("Risk Score:", result["final_risk_score"])
        print("Risk Level:", result["risk_level"])
        print("Output Validation: PASSED")

        passed += 1

    print("\n===== FINAL BACKEND STATUS =====")

    print(f"Tests Passed: {passed}/{len(test_cases)}")
    print("Model Integrity: PASSED")
    print("Backend Integration: SUCCESSFUL")
    print("Production Ready: NO")
