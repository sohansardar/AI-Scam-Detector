import sys
import csv
import json
import io
import unittest

from pathlib import Path
from uuid import uuid4
from unittest.mock import patch

BASE_DIR = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(BASE_DIR / "app"))

from utils import history_manager as hm

from utils.backend import analyze_message

from utils.report_generator import (
    generate_pdf_report,
    generate_csv_report,
    generate_json_report
)


class TestHistorySystem(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.sms_result = analyze_message(
            "Your bank account will be blocked. "
            "Verify your account immediately "
            "and share your OTP.",
            "SMS"
        )

        cls.url_result = analyze_message(
            "http://192.0.2.10/login/verify/otp",
            "URL"
        )

        cls.empty_evidence_result = analyze_message(
            "😀😀😀",
            "General Message"
        )

    def setUp(self):

        self.session = {}

        self.patcher = patch.object(
            hm.st,
            "session_state",
            self.session
        )

        self.patcher.start()
        self.addCleanup(self.patcher.stop)

        hm.initialize_history()

    def test_01_backend_integration(self):

        self.assertIn(
            "analysis_id",
            self.sms_result
        )

        self.assertIn(
            "final_risk_score",
            self.sms_result
        )

        self.assertFalse(
            self.sms_result["production_ready"]
        )

    def test_02_history_creation(self):

        self.assertTrue(
            hm.add_analysis(self.sms_result)
        )

        history = hm.get_history()

        self.assertEqual(len(history), 1)

        self.assertEqual(
            history[0]["analysis_id"],
            self.sms_result["analysis_id"]
        )

    def test_03_duplicate_prevention(self):

        hm.add_analysis(self.sms_result)

        self.assertFalse(
            hm.add_analysis(self.sms_result)
        )

        self.assertEqual(
            len(hm.get_history()), 1
        )

    def test_04_risk_filter(self):

        hm.add_analysis(self.sms_result)
        hm.add_analysis(self.url_result)

        level = self.sms_result["risk_level"]

        filtered = hm.get_filtered_history(
            risk_level=level
        )

        self.assertGreater(len(filtered), 0)

        self.assertTrue(all(
            item["risk_level"] == level
            for item in filtered
        ))

    def test_05_input_filter(self):

        hm.add_analysis(self.sms_result)
        hm.add_analysis(self.url_result)

        filtered = hm.get_filtered_history(
            input_type="SMS"
        )

        self.assertEqual(len(filtered), 1)

        self.assertEqual(
            filtered[0]["input_type"], "SMS"
        )

    def test_06_statistics(self):

        hm.add_analysis(self.sms_result)
        hm.add_analysis(self.url_result)

        stats = hm.get_history_statistics()

        self.assertEqual(
            stats["total_analyses"], 2
        )

        expected_average = round(
            (
                self.sms_result["final_risk_score"]
                + self.url_result["final_risk_score"]
            ) / 2,
            2
        )

        self.assertEqual(
            stats["average_risk_score"],
            expected_average
        )

        self.assertEqual(
            sum(stats["risk_distribution"].values()),
            2
        )

    def test_07_sensitive_data_exclusion(self):

        result = dict(self.sms_result)

        result["original_message"] = "PRIVATE_MESSAGE"
        result["raw_url"] = "PRIVATE_URL"
        result["matched_evidence"] = "PRIVATE_EVIDENCE"

        hm.add_analysis(result)

        history = hm.get_history()

        serialized = json.dumps(history)

        for secret in (
            "PRIVATE_MESSAGE",
            "PRIVATE_URL",
            "PRIVATE_EVIDENCE"
        ):
            self.assertNotIn(secret, serialized)

        allowed = set(hm.HISTORY_FIELDS) | {
            "deployment_mode",
            "calibrated_probability",
            "safety_verified"
        }

        self.assertEqual(
            set(history[0].keys()),
            allowed
        )

    def test_08_pdf_generation(self):

        hm.add_analysis(self.sms_result)

        report = generate_pdf_report(
            hm.get_history()
        )

        self.assertTrue(
            report.startswith(b"%PDF-")
        )

        self.assertGreater(len(report), 1000)

    def test_09_csv_generation(self):

        hm.add_analysis(self.sms_result)

        report = generate_csv_report(
            hm.get_history()
        )

        rows = list(csv.DictReader(
            io.StringIO(
                report.decode("utf-8-sig")
            )
        ))

        self.assertEqual(len(rows), 1)

        self.assertEqual(
            rows[0]["analysis_id"],
            self.sms_result["analysis_id"]
        )

    def test_10_json_generation(self):

        hm.add_analysis(self.sms_result)

        report = json.loads(
            generate_json_report(
                hm.get_history()
            )
        )

        self.assertEqual(
            report["total_records"], 1
        )

        self.assertFalse(
            report["production_ready"]
        )

        self.assertFalse(
            report["calibrated_probability"]
        )

    def test_11_export_privacy(self):

        result = dict(self.sms_result)

        result["original_message"] = "PRIVATE_MESSAGE"
        result["raw_url"] = "PRIVATE_URL"
        result["matched_evidence"] = "PRIVATE_EVIDENCE"

        csv_report = generate_csv_report([result])
        json_report = generate_json_report([result])

        for secret in (
            b"PRIVATE_MESSAGE",
            b"PRIVATE_URL",
            b"PRIVATE_EVIDENCE"
        ):

            self.assertNotIn(secret, csv_report)
            self.assertNotIn(secret, json_report)

    def test_12_individual_deletion(self):

        hm.add_analysis(self.sms_result)
        hm.add_analysis(self.url_result)

        self.assertTrue(
            hm.delete_analysis(
                self.sms_result["analysis_id"]
            )
        )

        self.assertEqual(
            len(hm.get_history()), 1
        )

        self.assertEqual(
            hm.get_history()[0]["analysis_id"],
            self.url_result["analysis_id"]
        )

    def test_13_storage_limit(self):

        latest_id = None

        for index in range(105):

            result = dict(self.sms_result)

            latest_id = str(uuid4())

            result["analysis_id"] = latest_id

            hm.add_analysis(result)

        history = hm.get_history()

        self.assertEqual(
            len(history),
            hm.MAX_HISTORY_RECORDS
        )

        self.assertEqual(
            history[0]["analysis_id"],
            latest_id
        )

    def test_14_insufficient_evidence(self):

        hm.add_analysis(
            self.empty_evidence_result
        )

        history = hm.get_history()

        self.assertIsNone(
            history[0]["final_risk_score"]
        )

        self.assertEqual(
            history[0]["risk_level"],
            "INSUFFICIENT EVIDENCE"
        )

        self.assertIsNone(
            hm.get_history_statistics()[
                "average_risk_score"
            ]
        )

        pdf = generate_pdf_report(history)

        self.assertTrue(
            pdf.startswith(b"%PDF-")
        )

        report = json.loads(
            generate_json_report(history)
        )

        self.assertIsNone(
            report["analysis_records"][0][
                "final_risk_score"
            ]
        )

    def test_15_clear_history(self):

        hm.add_analysis(self.sms_result)
        hm.add_analysis(self.url_result)

        hm.clear_history()

        self.assertEqual(
            hm.get_history(), []
        )

        self.assertEqual(
            hm.get_history_statistics()[
                "total_analyses"
            ],
            0
        )


if __name__ == "__main__":

    print("\n===== HISTORY SYSTEM TESTING =====\n")

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(
        TestHistorySystem
    )

    result = unittest.TextTestRunner(
        verbosity=2
    ).run(suite)

    passed = (
        result.testsRun
        - len(result.failures)
        - len(result.errors)
        - len(result.skipped)
    )

    print("\n===== FINAL TEST SUMMARY =====")

    print("Total Tests:", result.testsRun)
    print("Passed:", passed)
    print("Failures:", len(result.failures))
    print("Errors:", len(result.errors))
    print("Skipped:", len(result.skipped))

    success = (
        result.wasSuccessful()
        and result.testsRun == 15
        and passed == 15
    )

    print(
        "History System:",
        "PASSED" if success else "FAILED"
    )

    print("Production Ready: NO")

    sys.exit(0 if success else 1)
