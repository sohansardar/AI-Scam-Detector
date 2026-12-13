import sys
import unittest

from pathlib import Path
from uuid import uuid4
from datetime import datetime, timezone

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "app")
)

from utils.secure_export import validate_metadata


class TestRiskLevelCompatibility(unittest.TestCase):

    def make_record(self, level, score):

        return {
            "analysis_id": str(uuid4()),
            "timestamp_utc": datetime.now(
                timezone.utc
            ).isoformat(),
            "input_type": "SMS",
            "status": "completed",
            "risk_level": level,
            "base_risk_score": score,
            "final_risk_score": score,
            "processing_time_seconds": 0.01
        }

    def check_valid(self, level, score, expected):

        record = self.make_record(level, score)

        result = validate_metadata(record)

        self.assertEqual(
            result["risk_level"], expected
        )

        self.assertEqual(
            result["final_risk_score"], score
        )

        self.assertEqual(
            record["risk_level"], level
        )

    def check_invalid(self, level, score):

        with self.assertRaises(ValueError):

            validate_metadata(
                self.make_record(level, score)
            )


valid_cases = [
    ("LOW DETECTED RISK", 0, "LOW"),
    ("LOW DETECTED RISK", 29.99, "LOW"),
    ("SUSPICIOUS", 30, "SUSPICIOUS"),
    ("SUSPICIOUS", 59.99, "SUSPICIOUS"),
    ("HIGH RISK", 60, "HIGH"),
    ("HIGH RISK", 79.99, "HIGH"),
    ("CRITICAL RISK", 80, "CRITICAL"),
    ("CRITICAL RISK", 100, "CRITICAL"),
    ("INSUFFICIENT EVIDENCE", None,
     "INSUFFICIENT_EVIDENCE"),
    ("LOW", 10, "LOW"),
    ("HIGH", 70, "HIGH"),
    ("CRITICAL", 90, "CRITICAL"),
    ("INSUFFICIENT_EVIDENCE", None,
     "INSUFFICIENT_EVIDENCE")
]

invalid_cases = [
    ("UNKNOWN", 60),
    ("HIGH RISK", 10),
    ("LOW DETECTED RISK", 90),
    ("CRITICAL RISK", 60),
    ("INSUFFICIENT EVIDENCE", 50),
    ("HIGH RISK", None),
    ("CRITICAL RISK", 101)
]


def create_valid_test(case):

    def test(self):

        self.check_valid(*case)

    return test


def create_invalid_test(case):

    def test(self):

        self.check_invalid(*case)

    return test


for index, case in enumerate(valid_cases, 1):

    setattr(
        TestRiskLevelCompatibility,
        f"test_valid_{index:02d}",
        create_valid_test(case)
    )


for index, case in enumerate(invalid_cases, 1):

    setattr(
        TestRiskLevelCompatibility,
        f"test_invalid_{index:02d}",
        create_invalid_test(case)
    )


if __name__ == "__main__":

    unittest.main(verbosity=2)
