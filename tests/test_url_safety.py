import sys
import json
import unittest

from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "app")
)

from utils.url_safety_manager import (
    validate_url_score,
    classify_url_risk,
    build_url_safety_report
)


def sample(scores, combined=20):

    return {
        "final_risk_score": combined,
        "url_explanations": [
            {"combined_url_score": score}
            for score in scores
        ],
        "url_warnings": []
    }


class TestURLSafety(unittest.TestCase):

    def test_01_low_risk(self):
        self.assertEqual(
            classify_url_risk(10), "LOW"
        )

    def test_02_suspicious_risk(self):
        self.assertEqual(
            classify_url_risk(30), "SUSPICIOUS"
        )

    def test_03_high_risk(self):
        self.assertEqual(
            classify_url_risk(60), "HIGH"
        )

    def test_04_critical_risk(self):
        self.assertEqual(
            classify_url_risk(80), "CRITICAL"
        )

    def test_05_invalid_scores(self):
        for value in (
            -1, 101, None, True,
            "80", float("nan"), float("inf")
        ):
            self.assertIsNone(
                validate_url_score(value)
            )

    def test_06_no_urls(self):
        report = build_url_safety_report(
            sample([])
        )
        self.assertEqual(
            report["status"], "NO_URL_EVIDENCE"
        )

    def test_07_threshold_boundary(self):
        report = build_url_safety_report(
            sample([59.99, 60])
        )
        self.assertEqual(
            report["warning_count"], 1
        )

    def test_08_independent_warning(self):
        report = build_url_safety_report(
            sample([84.3], combined=20)
        )
        self.assertTrue(
            report["independent_warning"]
        )

    def test_09_lower_combined_score(self):
        report = build_url_safety_report(
            sample([84.3], combined=57.52)
        )
        self.assertTrue(
            report["lower_combined_risk"]
        )

    def test_10_multiple_urls(self):
        report = build_url_safety_report(
            sample([10, 65, 90])
        )
        self.assertEqual(
            report["warning_count"], 2
        )
        self.assertEqual(
            report["maximum_url_risk_score"], 90
        )

    def test_11_missing_score(self):
        report = build_url_safety_report(
            sample([None])
        )
        self.assertEqual(
            report["status"],
            "URL_ASSESSMENT_INCOMPLETE"
        )

    def test_12_partial_assessment(self):
        report = build_url_safety_report(
            sample([10, None])
        )
        self.assertEqual(
            report["status"],
            "URL_ASSESSMENT_INCOMPLETE"
        )

    def test_13_low_risk_disclaimer(self):
        report = build_url_safety_report(
            sample([10])
        )
        self.assertFalse(
            report["safety_verified"]
        )
        self.assertIn(
            "does not establish",
            report["disclaimer"]
        )

    def test_14_safety_flags(self):
        report = build_url_safety_report(
            sample([90])
        )
        for key in (
            "website_visited",
            "automatic_url_opening",
            "automatic_blocking",
            "safety_verified",
            "calibrated_probability"
        ):
            self.assertFalse(report[key])

    def test_15_raw_url_exclusion(self):
        data = sample([90])
        data["url_explanations"][0]["url"] = (
            "https://example.invalid/private"
        )
        report = build_url_safety_report(data)
        self.assertNotIn(
            "example.invalid",
            json.dumps(report)
        )

    def test_16_backend_warning_fallback(self):
        data = sample([])
        data["url_warnings"] = [
            {"url_risk_score": 85}
        ]
        report = build_url_safety_report(data)
        self.assertTrue(
            report["independent_warning"]
        )

    def test_17_warning_deduplication(self):
        data = sample([85])
        data["url_warnings"] = [
            {"url_risk_score": 85}
        ]
        report = build_url_safety_report(data)
        self.assertEqual(
            report["warning_count"], 1
        )

    def test_18_score_preservation(self):
        data = sample([84.3], combined=57.52)
        report = build_url_safety_report(data)
        self.assertEqual(
            report["combined_risk_score"], 57.52
        )
        self.assertEqual(
            report["maximum_url_risk_score"], 84.3
        )

    def test_19_invalid_result(self):
        with self.assertRaises(TypeError):
            build_url_safety_report(None)

    def test_20_missing_combined_score(self):
        report = build_url_safety_report(
            sample([90], combined=None)
        )
        self.assertTrue(
            report["independent_warning"]
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
