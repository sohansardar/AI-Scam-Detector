
import sys
import json
import time
import unittest
import io

from pathlib import Path
from datetime import datetime, timezone
from uuid import UUID


# Project paths

BASE_DIR = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(BASE_DIR / "src"))

REPORT_DIR = BASE_DIR / "reports/risk_analysis"

REPORT_DIR.mkdir(parents=True, exist_ok=True)


# Import project modules

from text_analyzer import analyze_text
from url_analyzer import analyze_urls
from rule_engine import analyze_rules
from risk_engine import analyze_risk
from explainable_ai import explain_risk
from scam_detector import detect_scam


# Test samples

NORMAL_MESSAGE = (
    "Hi, are you coming to college tomorrow?"
)

BANKING_SCAM = (
    "Your bank account will be blocked. "
    "Verify your account immediately "
    "and share your OTP."
)

JOB_SCAM = (
    "You are selected for a work from home job. "
    "Pay Rs 1500 registration fee to start earning."
)

PRIZE_SCAM = (
    "Congratulations! You have won a free cash prize. "
    "Claim your reward now!"
)

NORMAL_URL = "https://www.apple.com/macbook-air/"

SUSPICIOUS_URL = (
    "http://192.0.2.10/login/verify/otp"
)

MIXED_MESSAGE = (
    "Verify your account immediately at "
    + SUSPICIOUS_URL
)

SAFETY_MESSAGE = (
    "Never share your OTP with anyone."
)


class TestScamDetector(unittest.TestCase):

    # Text analysis tests

    def test_01_normal_text(self):

        result = analyze_text(NORMAL_MESSAGE)

        self.assertEqual(result["prediction"], 0)


    def test_02_spam_text(self):

        result = analyze_text(PRIZE_SCAM)

        self.assertEqual(result["prediction"], 1)


    def test_03_unknown_vocabulary(self):

        result = analyze_text("🦋🌈🪐")

        self.assertEqual(
            result["status"],
            "insufficient_evidence"
        )

        self.assertIsNone(
            result["text_risk_score"]
        )


    def test_04_empty_text(self):

        result = analyze_text("")

        self.assertEqual(
            result["status"], "no_input"
        )


    # URL analysis tests

    def test_05_normal_url(self):

        result = analyze_urls(NORMAL_URL)

        self.assertEqual(result["url_count"], 1)

        self.assertLess(
            result["url_risk_score"], 30
        )


    def test_06_suspicious_url(self):

        result = analyze_urls(SUSPICIOUS_URL)

        self.assertGreaterEqual(
            result["url_risk_score"], 60
        )


    def test_07_multiple_urls(self):

        result = analyze_urls(
            NORMAL_URL + " " + SUSPICIOUS_URL
        )

        self.assertEqual(result["url_count"], 2)

        scores = [

            item["url_risk_score"]

            for item in result["results"]

            if item.get("status") == "completed"

        ]

        self.assertEqual(len(scores), 2)

        self.assertAlmostEqual(

            result["url_risk_score"],

            max(scores),

            places=2

        )


    def test_08_no_url(self):

        result = analyze_urls(NORMAL_MESSAGE)

        self.assertEqual(
            result["status"], "no_urls_found"
        )

        self.assertIsNone(
            result["url_risk_score"]
        )


    # Rule engine tests

    def test_09_normal_message_rules(self):

        result = analyze_rules(NORMAL_MESSAGE)

        self.assertEqual(
            result["rule_risk_score"], 0
        )


    def test_10_otp_detection(self):

        result = analyze_rules(BANKING_SCAM)

        names = {

            item["rule"]

            for item in result["detected_rules"]

        }

        self.assertIn("otp_request", names)


    def test_11_job_payment_detection(self):

        result = analyze_rules(JOB_SCAM)

        names = {

            item["rule"]

            for item in result["detected_rules"]

        }

        self.assertIn(
            "job_offer_payment", names
        )


    # Combined risk engine tests

    def test_12_normal_message_risk(self):

        result = analyze_risk(NORMAL_MESSAGE)

        self.assertEqual(

            result["risk_level"],

            "LOW DETECTED RISK"

        )


    def test_13_banking_scam_risk(self):

        result = analyze_risk(BANKING_SCAM)

        self.assertGreaterEqual(

            result["final_risk_score"], 80

        )


    def test_14_job_scam_priority(self):

        result = analyze_risk(JOB_SCAM)

        self.assertGreaterEqual(

            result["final_risk_score"], 60

        )

        self.assertTrue(
            result["priority_adjustments"]
        )


    def test_15_prize_scam_risk(self):

        result = analyze_risk(PRIZE_SCAM)

        self.assertGreaterEqual(

            result["final_risk_score"], 30

        )


    def test_16_negation_handling(self):

        result = analyze_risk(SAFETY_MESSAGE)

        self.assertGreaterEqual(

            result["negated_requests_removed"], 1

        )

        self.assertEqual(

            result["component_scores"]
            ["rule_based_analysis"],

            0

        )


    def test_17_insufficient_evidence(self):

        result = analyze_risk("🦋🌈🪐")

        self.assertIsNone(

            result["final_risk_score"]

        )


    def test_18_score_boundaries(self):

        samples = [

            NORMAL_MESSAGE,

            BANKING_SCAM,

            JOB_SCAM,

            PRIZE_SCAM,

            NORMAL_URL,

            SUSPICIOUS_URL,

            MIXED_MESSAGE

        ]

        for sample in samples:

            with self.subTest(sample=sample):

                result = analyze_risk(sample)

                score = result["final_risk_score"]

                self.assertIsNotNone(score)

                self.assertGreaterEqual(score, 0)

                self.assertLessEqual(score, 100)


    def test_19_normalized_weights(self):

        result = analyze_risk(MIXED_MESSAGE)

        weights = result["normalized_weights"]

        self.assertAlmostEqual(

            sum(weights.values()), 1.0,

            places=6

        )


    def test_20_url_rule_deduplication(self):

        result = analyze_risk(MIXED_MESSAGE)

        rules = result["rule_analysis"][
            "detected_rules"
        ]

        names = {

            item["rule"] for item in rules

        }

        self.assertNotIn(
            "suspicious_link", names
        )


    # Explainable AI tests

    def test_21_xai_report(self):

        result = analyze_risk(BANKING_SCAM)

        report = explain_risk(result)

        self.assertEqual(

            report["final_risk_score"],

            result["final_risk_score"]

        )

        self.assertTrue(report["summary"])

        self.assertTrue(
            report["rule_explanations"]
        )


    def test_22_xai_contributions(self):

        report = explain_risk(

            analyze_risk(BANKING_SCAM)

        )

        total = sum(

            item["risk_contribution"]

            for item in
            report["component_contributions"]

        )

        self.assertAlmostEqual(

            total,

            report["base_risk_score"],

            places=2

        )


    def test_23_safety_recommendations(self):

        report = explain_risk(

            analyze_risk(BANKING_SCAM)

        )

        recommendations = " ".join(

            report["safety_recommendations"]

        )

        self.assertIn("OTP", recommendations)


    # Unified application tests

    def test_24_all_input_modes(self):

        modes = [

            "SMS",

            "Email",

            "WhatsApp",

            "Job Offer",

            "URL",

            "General Message"

        ]

        for mode in modes:

            with self.subTest(mode=mode):

                sample = (

                    NORMAL_URL

                    if mode == "URL"

                    else NORMAL_MESSAGE

                )

                report = detect_scam(sample, mode)

                self.assertEqual(

                    report["input_type"], mode

                )

                self.assertEqual(

                    report["status"], "completed"

                )


    def test_25_separate_url_warning(self):

        report = detect_scam(MIXED_MESSAGE)

        self.assertTrue(report["url_warnings"])


    def test_26_unique_analysis_id(self):

        first = detect_scam(NORMAL_MESSAGE)

        second = detect_scam(NORMAL_MESSAGE)

        UUID(first["analysis_id"])

        UUID(second["analysis_id"])

        self.assertNotEqual(

            first["analysis_id"],

            second["analysis_id"]

        )


    def test_27_json_serialization(self):

        report = detect_scam(JOB_SCAM)

        encoded = json.dumps(

            report, allow_nan=False

        )

        decoded = json.loads(encoded)

        self.assertEqual(

            decoded["final_risk_score"],

            report["final_risk_score"]

        )


    def test_28_safety_flags(self):

        report = detect_scam(SUSPICIOUS_URL)

        flags = [

            "website_visited",

            "safety_verified",

            "automatic_blocking",

            "input_saved_to_disk",

            "calibrated_probability",

            "production_ready"

        ]

        for flag in flags:

            with self.subTest(flag=flag):

                self.assertIs(report[flag], False)


    # Input validation tests

    def test_29_empty_input(self):

        with self.assertRaises(ValueError):

            detect_scam("   ")


    def test_30_invalid_input_type(self):

        with self.assertRaises(TypeError):

            detect_scam(12345)


    def test_31_invalid_category(self):

        with self.assertRaises(ValueError):

            detect_scam(

                NORMAL_MESSAGE, "Invalid Mode"

            )


    def test_32_maximum_input_length(self):

        with self.assertRaises(ValueError):

            detect_scam("a" * 20001)


# Automated test execution

def run_automated_tests():

    start_time = time.perf_counter()

    output = io.StringIO()

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(

        TestScamDetector

    )

    runner = unittest.TextTestRunner(

        stream=output,

        verbosity=2

    )

    result = runner.run(suite)

    elapsed = time.perf_counter() - start_time

    total = result.testsRun

    failures = len(result.failures)

    errors = len(result.errors)

    skipped = len(result.skipped)

    unsuccessful_tests = {

        str(test)

        for test, _ in

        result.failures + result.errors

    }

    passed = sum(

        1 for line in output.getvalue().splitlines()

        if line.startswith("test_")

        and line.endswith(" ... ok")

    )

    pass_rate = (

        passed / total * 100

        if total else 0

    )

    summary = {

        "project": "AI Scam Detector",

        "testing_framework": "unittest",

        "timestamp_utc": datetime.now(
            timezone.utc
        ).isoformat(),

        "total_tests": total,

        "passed": passed,

        "failure_events": failures,

        "error_events": errors,

        "skipped": skipped,

        "pass_rate_percent": round(
            pass_rate, 2
        ),

        "execution_time_seconds": round(
            elapsed, 4
        ),

        "failed_or_error_entries": sorted(
            unsuccessful_tests
        ),

        "test_status": (

            "PASSED"

            if result.wasSuccessful()
            and passed == total

            else "REVIEW_REQUIRED"

        ),

        "test_type":
            "Functional regression testing",

        "production_ready": False

    }

    text_path = (

        REPORT_DIR /

        "automated_test_report.txt"

    )

    json_path = (

        REPORT_DIR /

        "automated_test_summary.json"

    )

    text_path.write_text(

        output.getvalue(),

        encoding="utf-8"

    )

    json_path.write_text(

        json.dumps(summary, indent=4),

        encoding="utf-8"

    )

    print(output.getvalue())

    print("\n===== AUTOMATED TEST SUMMARY =====")

    print(json.dumps(summary, indent=4))

    print("\nReports saved:")

    print(text_path)

    print(json_path)

    return result.wasSuccessful() and passed == total


if __name__ == "__main__":

    success = run_automated_tests()

    sys.exit(0 if success else 1)
