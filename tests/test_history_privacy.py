import sys
import unittest

from pathlib import Path
from unittest.mock import patch
from uuid import uuid4
from datetime import datetime, timezone

BASE_DIR = Path(
    __file__
).resolve().parents[1]

sys.path.insert(
    0, str(BASE_DIR / "app")
)

from utils import history_privacy as hp


class TestHistoryPrivacy(unittest.TestCase):

    def setUp(self):

        self.state = {}

        patcher = patch.object(
            hp.st,
            "session_state",
            self.state
        )

        patcher.start()

        self.addCleanup(patcher.stop)

    def sample_result(self):

        return {
            "analysis_id": str(uuid4()),

            "timestamp_utc": datetime.now(
                timezone.utc
            ).isoformat(),

            "input_type": "SMS",
            "status": "completed",
            "risk_level": "HIGH",
            "base_risk_score": 65.0,
            "final_risk_score": 70.0,
            "processing_time_seconds": 0.01,

            "original_message":
                "SYNTHETIC_PRIVATE_MESSAGE",

            "raw_url":
                "https://example.invalid/private",

            "matched_evidence":
                "SYNTHETIC_PRIVATE_EVIDENCE"
        }

    def test_01_history_disabled_by_default(self):

        self.assertFalse(
            hp.is_history_enabled()
        )

    def test_02_recording_without_consent(self):

        result = hp.record_analysis(
            self.sample_result()
        )

        self.assertFalse(
            result["recorded"]
        )

        self.assertEqual(
            hp.get_private_history(), []
        )

    def test_03_enable_history(self):

        hp.enable_history()

        self.assertTrue(
            hp.is_history_enabled()
        )

    def test_04_record_with_consent(self):

        hp.enable_history()

        result = hp.record_analysis(
            self.sample_result()
        )

        self.assertTrue(
            result["recorded"]
        )

        self.assertEqual(
            len(hp.get_private_history()), 1
        )

    def test_05_metadata_only(self):

        hp.enable_history()

        hp.record_analysis(
            self.sample_result()
        )

        history = hp.get_private_history()

        self.assertEqual(len(history), 1)

        record = history[0]

        for field in (
            "original_message",
            "raw_url",
            "matched_evidence"
        ):

            self.assertNotIn(field, record)

        self.assertNotIn(
            "SYNTHETIC_PRIVATE_MESSAGE",
            str(history)
        )

    def test_06_duplicate_prevention(self):

        hp.enable_history()

        sample = self.sample_result()

        hp.record_analysis(sample)
        hp.record_analysis(sample)

        self.assertEqual(
            len(hp.get_private_history()), 1
        )

    def test_07_withdraw_history_consent(self):

        hp.enable_history()

        hp.record_analysis(
            self.sample_result()
        )

        hp.disable_history()

        self.assertFalse(
            hp.is_history_enabled()
        )

        self.assertEqual(
            hp.get_history(), []
        )

    def test_08_record_after_withdrawal(self):

        hp.enable_history()
        hp.disable_history()

        result = hp.record_analysis(
            self.sample_result()
        )

        self.assertFalse(
            result["recorded"]
        )

    def test_09_history_limit(self):

        hp.enable_history()

        for _ in range(105):

            hp.record_analysis(
                self.sample_result()
            )

        self.assertEqual(
            len(hp.get_private_history()),
            100
        )

    def test_10_clear_current_analysis(self):

        self.state["scanner_message"] = (
            "SYNTHETIC_PRIVATE_MESSAGE"
        )

        self.state["scanner_result"] = (
            self.sample_result()
        )

        hp.clear_current_analysis()

        self.assertNotIn(
            "scanner_message", self.state
        )

        self.assertNotIn(
            "scanner_result", self.state
        )

    def test_11_reset_session_privacy(self):

        hp.enable_history()

        hp.grant_consent("analysis")
        hp.grant_consent("export")

        hp.record_analysis(
            self.sample_result()
        )

        self.state["scanner_message"] = "test"
        self.state["scanner_result"] = {}
        self.state["history_export_consent"] = True

        hp.reset_session_privacy()

        for name in (
            "analysis",
            "history",
            "export"
        ):

            self.assertFalse(
                hp.has_consent(name)
            )

        self.assertEqual(
            hp.get_history(), []
        )

        self.assertNotIn(
            "scanner_message", self.state
        )

        self.assertNotIn(
            "scanner_result", self.state
        )

        self.assertNotIn(
            "history_export_consent", self.state
        )

    def test_12_privacy_status(self):

        status = hp.get_history_privacy_status()

        self.assertFalse(
            status["history_enabled"]
        )

        self.assertTrue(
            status["metadata_only"]
        )

        self.assertFalse(
            status["automatic_disk_storage"]
        )

        self.assertFalse(
            status["production_ready"]
        )

    def test_13_disabled_history_clears_old_records(self):

        hp.enable_history()

        hp.record_analysis(
            self.sample_result()
        )

        hp.revoke_consent("history")

        self.assertEqual(
            hp.get_private_history(), []
        )

        self.assertEqual(
            hp.get_history(), []
        )

    def test_14_history_withdrawal_revokes_export(self):

        hp.enable_history()

        hp.grant_consent("export")

        hp.disable_history()

        self.assertFalse(
            hp.has_consent("export")
        )

    def test_15_invalid_result(self):

        hp.enable_history()

        with self.assertRaises(ValueError):

            hp.record_analysis(None)


if __name__ == "__main__":

    unittest.main(verbosity=2)
