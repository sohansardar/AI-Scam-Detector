import sys
import copy
import unittest

from pathlib import Path
from unittest.mock import patch
from uuid import uuid4
from datetime import datetime, timezone

BASE_DIR = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(BASE_DIR / "app"))

from utils import consent_manager
from utils import privacy_manager
from utils import privacy_settings_manager as settings
from utils import analysis_consent
from utils import backend
from utils import secure_export

from utils.history_privacy import (
    record_analysis,
    get_private_history
)


MESSAGE = "Share your OTP 987654 immediately."


class TestSafetyFailures(unittest.TestCase):

    def setUp(self):

        self.state = {}

        self.patcher = patch.object(
            consent_manager.st,
            "session_state",
            self.state
        )

        self.patcher.start()
        self.addCleanup(self.patcher.stop)

        self.config = (
            privacy_manager.load_privacy_config()
        )

    def make_record(self):

        return {
            "analysis_id": str(uuid4()),
            "timestamp_utc": datetime.now(
                timezone.utc
            ).isoformat(),
            "input_type": "SMS",
            "status": "completed",
            "risk_level": "HIGH RISK",
            "base_risk_score": 65,
            "final_risk_score": 70,
            "processing_time_seconds": 0.01
        }

    def prepare_export(self):

        settings.update_history_permission(True)

        record_analysis(self.make_record())

        consent_manager.grant_consent("export")

        return get_private_history()

    def check_unsafe_config(
        self, section, key, value
    ):

        config = copy.deepcopy(self.config)

        config[section][key] = value

        with self.assertRaises(ValueError):

            privacy_manager.validate_privacy_config(
                config
            )

    def test_01_analysis_consent_required(self):

        self.check_unsafe_config(
            "consent",
            "require_analysis_consent",
            False
        )

    def test_02_history_consent_required(self):

        self.check_unsafe_config(
            "consent",
            "require_history_consent",
            False
        )

    def test_03_export_consent_required(self):

        self.check_unsafe_config(
            "consent",
            "require_export_consent",
            False
        )

    def test_04_default_analysis_denied(self):

        self.check_unsafe_config(
            "consent",
            "default_analysis_consent",
            True
        )

    def test_05_original_message_storage_blocked(self):

        self.check_unsafe_config(
            "data_storage",
            "store_original_messages",
            True
        )

    def test_06_raw_url_storage_blocked(self):

        self.check_unsafe_config(
            "data_storage",
            "store_raw_urls",
            True
        )

    def test_07_evidence_storage_blocked(self):

        self.check_unsafe_config(
            "data_storage",
            "store_matched_evidence",
            True
        )

    def test_08_automatic_disk_storage_blocked(self):

        self.check_unsafe_config(
            "data_storage",
            "automatic_disk_storage",
            True
        )

    def test_09_sensitive_protection_required(self):

        self.check_unsafe_config(
            "sensitive_data",
            "protection_enabled",
            False
        )

    def test_10_display_masking_required(self):

        self.check_unsafe_config(
            "sensitive_data",
            "mask_sensitive_display",
            False
        )

    def test_11_original_input_logging_blocked(self):

        self.check_unsafe_config(
            "sensitive_data",
            "log_original_input",
            True
        )

    def test_12_website_visits_blocked(self):

        self.check_unsafe_config(
            "url_safety",
            "allow_website_visits",
            True
        )

    def test_13_automatic_url_opening_blocked(self):

        self.check_unsafe_config(
            "url_safety",
            "allow_automatic_url_opening",
            True
        )

    def test_14_metadata_only_export_required(self):

        self.check_unsafe_config(
            "report_export",
            "metadata_only",
            False
        )

    def test_15_csv_injection_protection_required(self):

        self.check_unsafe_config(
            "report_export",
            "prevent_csv_formula_injection",
            False
        )

    def test_16_automatic_blocking_rejected(self):

        self.check_unsafe_config(
            "safety",
            "allow_automatic_blocking",
            True
        )

    def test_17_false_production_claim_rejected(self):

        self.check_unsafe_config(
            "safety",
            "production_ready",
            True
        )

    def test_18_missing_configuration_section(self):

        config = copy.deepcopy(self.config)

        del config["consent"]

        with self.assertRaises(ValueError):

            privacy_manager.validate_privacy_config(
                config
            )

    def test_19_configuration_failure_blocks_analysis(self):

        settings.authorize_analysis()

        with patch.object(
            settings,
            "load_privacy_config",
            side_effect=ValueError(
                "Simulated configuration failure"
            )
        ):

            with patch.object(
                analysis_consent,
                "analyze_message"
            ) as mock_backend:

                with self.assertRaises(ValueError):

                    analysis_consent.analyze_with_consent(
                        MESSAGE, "SMS"
                    )

                mock_backend.assert_not_called()

    def test_20_backend_failure_propagation(self):

        settings.authorize_analysis()

        with patch.object(
            analysis_consent,
            "analyze_message",
            side_effect=RuntimeError(
                "Simulated backend failure"
            )
        ):

            with self.assertRaises(RuntimeError):

                analysis_consent.analyze_with_consent(
                    MESSAGE, "SMS"
                )

        self.assertNotIn(
            "scanner_result", self.state
        )

        self.assertEqual(
            len(get_private_history()), 0
        )

    def test_21_model_integrity_failure(self):

        with patch.object(
            backend,
            "verify_model_integrity",
            side_effect=ValueError(
                "Simulated checksum failure"
            )
        ):

            with patch.object(
                backend,
                "detect_scam"
            ) as mock_detector:

                with self.assertRaises(Exception):

                    backend.analyze_message(
                        MESSAGE, "SMS"
                    )

                mock_detector.assert_not_called()

    def test_22_invalid_backend_output_rejected(self):

        with patch.object(
            backend,
            "detect_scam",
            return_value={}
        ):

            with self.assertRaises(Exception):

                backend.analyze_message(
                    MESSAGE, "SMS"
                )

    def test_23_malformed_consent_state(self):

        self.state[
            consent_manager.CONSENT_STATE_KEY
        ] = "INVALID_STATE"

        self.assertFalse(
            consent_manager.has_consent(
                "analysis"
            )
        )

        self.assertFalse(
            consent_manager.has_consent(
                "history"
            )
        )

        self.assertFalse(
            consent_manager.has_consent(
                "export"
            )
        )

    def test_24_invalid_risk_level_rejected(self):

        record = self.make_record()

        record["risk_level"] = "SAFE"

        with self.assertRaises(ValueError):

            secure_export.validate_metadata(
                record
            )

    def test_25_nan_score_rejected(self):

        record = self.make_record()

        record["final_risk_score"] = float("nan")

        with self.assertRaises(ValueError):

            secure_export.validate_metadata(
                record
            )

    def test_26_infinite_score_rejected(self):

        record = self.make_record()

        record["final_risk_score"] = float("inf")

        with self.assertRaises(ValueError):

            secure_export.validate_metadata(
                record
            )

    def test_27_boolean_score_rejected(self):

        record = self.make_record()

        record["final_risk_score"] = True

        with self.assertRaises(ValueError):

            secure_export.validate_metadata(
                record
            )

    def test_28_export_failure_consumes_consent(self):

        records = self.prepare_export()

        with patch.object(
            secure_export,
            "generate_json_report",
            side_effect=RuntimeError(
                "Simulated report failure"
            )
        ):

            with self.assertRaises(RuntimeError):

                secure_export.generate_secure_export(
                    records, "JSON"
                )

        self.assertFalse(
            consent_manager.has_consent(
                "export"
            )
        )

    def test_29_failed_export_cannot_retry(self):

        records = self.prepare_export()

        with patch.object(
            secure_export,
            "generate_json_report",
            side_effect=RuntimeError(
                "Simulated report failure"
            )
        ):

            with self.assertRaises(RuntimeError):

                secure_export.generate_secure_export(
                    records, "JSON"
                )

        with self.assertRaises(PermissionError):

            secure_export.generate_secure_export(
                records, "JSON"
            )

    def test_30_reset_after_backend_failure(self):

        settings.authorize_analysis()
        settings.update_history_permission(True)

        self.state["scanner_message"] = MESSAGE

        with patch.object(
            analysis_consent,
            "analyze_message",
            side_effect=RuntimeError(
                "Simulated backend failure"
            )
        ):

            with self.assertRaises(RuntimeError):

                analysis_consent.analyze_with_consent(
                    MESSAGE, "SMS"
                )

        settings.reset_all_privacy_settings()

        self.assertNotIn(
            "scanner_message", self.state
        )

        self.assertNotIn(
            "scanner_result", self.state
        )

        self.assertEqual(
            len(get_private_history()), 0
        )

        for permission in [
            "analysis", "history", "export"
        ]:

            self.assertFalse(
                consent_manager.has_consent(
                    permission
                )
            )


if __name__ == "__main__":

    unittest.main(verbosity=2)
