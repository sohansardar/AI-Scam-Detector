import sys
import unittest

from pathlib import Path
from unittest.mock import patch
from copy import deepcopy

BASE_DIR = Path(
    __file__
).resolve().parents[1]

sys.path.insert(
    0, str(BASE_DIR / "app")
)

from utils import consent_manager as cm


class TestConsentManager(unittest.TestCase):

    def setUp(self):

        self.state = {}

        self.patcher = patch.object(
            cm.st,
            "session_state",
            self.state
        )

        self.patcher.start()

        self.addCleanup(
            self.patcher.stop
        )

    def test_01_default_analysis_denied(self):

        self.assertFalse(
            cm.has_consent("analysis")
        )

    def test_02_default_history_denied(self):

        self.assertFalse(
            cm.has_consent("history")
        )

    def test_03_default_export_denied(self):

        self.assertFalse(
            cm.has_consent("export")
        )

    def test_04_grant_analysis(self):

        cm.grant_consent("analysis")

        self.assertTrue(
            cm.has_consent("analysis")
        )

    def test_05_grant_history(self):

        cm.grant_consent("history")

        self.assertTrue(
            cm.has_consent("history")
        )

    def test_06_grant_export(self):

        cm.grant_consent("export")

        self.assertTrue(
            cm.has_consent("export")
        )

    def test_07_independent_permissions(self):

        cm.grant_consent("analysis")

        self.assertFalse(
            cm.has_consent("history")
        )

        self.assertFalse(
            cm.has_consent("export")
        )

    def test_08_unauthorized_operation(self):

        for name in cm.CONSENT_TYPES:

            with self.assertRaises(
                cm.ConsentRequiredError
            ):

                cm.require_consent(name)

    def test_09_authorized_operation(self):

        cm.grant_consent("analysis")

        self.assertTrue(
            cm.require_consent("analysis")
        )

    def test_10_revoke_individual(self):

        cm.grant_consent("analysis")

        cm.revoke_consent("analysis")

        self.assertFalse(
            cm.has_consent("analysis")
        )

        with self.assertRaises(
            cm.ConsentRequiredError
        ):

            cm.require_consent("analysis")

    def test_11_revoke_all(self):

        for name in cm.CONSENT_TYPES:

            cm.grant_consent(name)

        cm.revoke_all_consents()

        for name in cm.CONSENT_TYPES:

            self.assertFalse(
                cm.has_consent(name)
            )

    def test_12_one_time_export_consent(self):

        cm.grant_consent("export")

        self.assertTrue(
            cm.consume_export_consent()
        )

        self.assertFalse(
            cm.has_consent("export")
        )

        with self.assertRaises(
            cm.ConsentRequiredError
        ):

            cm.consume_export_consent()

    def test_13_invalid_consent_type(self):

        with self.assertRaises(ValueError):

            cm.grant_consent("unknown")

    def test_14_invalid_consent_value(self):

        for value in ("true", 1, None):

            with self.assertRaises(ValueError):

                cm.set_consent(
                    "analysis", value
                )

    def test_15_policy_version_reset(self):

        cm.grant_consent("analysis")
        cm.grant_consent("history")
        cm.grant_consent("export")

        config = deepcopy(
            cm.load_privacy_config()
        )

        config[
            "privacy_policy_version"
        ] = "2.0"

        with patch.object(
            cm,
            "load_privacy_config",
            return_value=config
        ):

            for name in cm.CONSENT_TYPES:

                self.assertFalse(
                    cm.has_consent(name)
                )

            self.assertEqual(
                cm.get_consent_status()[
                    "policy_version"
                ],
                "2.0"
            )


if __name__ == "__main__":

    unittest.main(verbosity=2)
