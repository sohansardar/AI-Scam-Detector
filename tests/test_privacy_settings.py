import sys
import ast
import unittest

from pathlib import Path
from unittest.mock import patch

BASE_DIR = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(BASE_DIR / "app"))

from utils import consent_manager
from utils import privacy_settings_manager as settings
from utils import analysis_consent as analysis


class TestPrivacySettings(unittest.TestCase):

    def setUp(self):

        self.state = {}

        self.patcher = patch.object(
            consent_manager.st,
            "session_state",
            self.state
        )

        self.patcher.start()
        self.addCleanup(self.patcher.stop)

    def test_01_default_analysis_denied(self):

        self.assertFalse(
            settings.get_settings_status()[
                "analysis_consent"
            ]
        )

    def test_02_default_history_disabled(self):

        self.assertFalse(
            settings.get_settings_status()[
                "history_consent"
            ]
        )

    def test_03_default_export_denied(self):

        self.assertFalse(
            settings.get_settings_status()[
                "export_consent"
            ]
        )

    def test_04_default_history_empty(self):

        self.assertEqual(
            settings.get_settings_status()[
                "history_records"
            ],
            0
        )

    def test_05_analysis_authorization(self):

        settings.authorize_analysis()

        self.assertTrue(
            analysis.is_analysis_authorized()
        )

    def test_06_analysis_withdrawal(self):

        settings.authorize_analysis()
        settings.withdraw_analysis_consent()

        self.assertFalse(
            analysis.is_analysis_authorized()
        )

    def test_07_unauthorized_backend_blocked(self):

        with patch(
            "utils.analysis_consent.analyze_message"
        ) as backend:

            with self.assertRaises(PermissionError):

                analysis.analyze_with_consent(
                    "Synthetic test", "SMS"
                )

            backend.assert_not_called()

    def test_08_authorized_backend_call(self):

        settings.authorize_analysis()

        with patch(
            "utils.analysis_consent.analyze_message",
            return_value={"status": "TEST_SUCCESS"}
        ) as backend:

            result = analysis.analyze_with_consent(
                "Synthetic test", "SMS"
            )

            backend.assert_called_once_with(
                "Synthetic test", "SMS"
            )

            self.assertEqual(
                result["status"],
                "TEST_SUCCESS"
            )

    def test_09_withdrawal_blocks_backend(self):

        settings.authorize_analysis()
        settings.withdraw_analysis_consent()

        with patch(
            "utils.analysis_consent.analyze_message"
        ) as backend:

            with self.assertRaises(PermissionError):

                analysis.analyze_with_consent(
                    "Synthetic test", "SMS"
                )

            backend.assert_not_called()

    def test_10_withdrawal_clears_input(self):

        settings.authorize_analysis()

        self.state["scanner_message"] = "Test"

        settings.withdraw_analysis_consent()

        self.assertNotIn(
            "scanner_message", self.state
        )

    def test_11_withdrawal_clears_result(self):

        self.state["scanner_result"] = {
            "test": True
        }

        settings.withdraw_analysis_consent()

        self.assertNotIn(
            "scanner_result", self.state
        )

    def test_12_enable_history(self):

        settings.update_history_permission(True)

        self.assertTrue(
            settings.get_settings_status()[
                "history_consent"
            ]
        )

    def test_13_disable_history(self):

        settings.update_history_permission(True)
        settings.update_history_permission(False)

        self.assertFalse(
            settings.get_settings_status()[
                "history_consent"
            ]
        )

    def test_14_invalid_history_permission(self):

        with self.assertRaises(TypeError):

            settings.update_history_permission(
                "true"
            )

    def test_15_history_consent_independent(self):

        settings.update_history_permission(True)

        self.assertFalse(
            analysis.is_analysis_authorized()
        )

    def test_16_analysis_consent_independent(self):

        settings.authorize_analysis()

        self.assertFalse(
            settings.get_settings_status()[
                "history_consent"
            ]
        )

    def test_17_discard_prepared_export(self):

        self.state["secure_prepared_export"] = {
            "test": True
        }

        settings.discard_export()

        self.assertNotIn(
            "secure_prepared_export", self.state
        )

    def test_18_discard_revokes_export(self):

        consent_manager.grant_consent("export")

        settings.discard_export()

        self.assertFalse(
            consent_manager.has_consent("export")
        )

    def test_19_clear_current_analysis(self):

        self.state["scanner_message"] = "Test"
        self.state["scanner_result"] = {"test": True}

        settings.remove_current_analysis()

        self.assertNotIn(
            "scanner_message", self.state
        )

        self.assertNotIn(
            "scanner_result", self.state
        )

    def test_20_clear_preserves_analysis_consent(self):

        settings.authorize_analysis()

        settings.remove_current_analysis()

        self.assertTrue(
            analysis.is_analysis_authorized()
        )

    def test_21_reset_all_permissions(self):

        for permission in [
            "analysis", "history", "export"
        ]:

            consent_manager.grant_consent(permission)

        settings.reset_all_privacy_settings()

        for permission in [
            "analysis", "history", "export"
        ]:

            self.assertFalse(
                consent_manager.has_consent(
                    permission
                )
            )

    def test_22_reset_removes_session_data(self):

        settings.update_history_permission(True)

        self.state["scanner_message"] = "Test"
        self.state["scanner_result"] = {"test": True}
        self.state["secure_prepared_export"] = {
            "test": True
        }
        self.state["analysis_history"] = [
            {"test": True}
        ]

        settings.reset_all_privacy_settings()

        for key in [
            "scanner_message",
            "scanner_result",
            "secure_prepared_export"
        ]:

            self.assertNotIn(key, self.state)

        self.assertEqual(
            settings.get_settings_status()[
                "history_records"
            ],
            0
        )

    def test_23_mandatory_safety_controls(self):

        controls = (
            settings.get_mandatory_safety_controls()
        )

        self.assertEqual(len(controls), 9)

        self.assertTrue(
            all(
                value is True
                for value in controls.values()
            )
        )

    def test_24_session_only_storage(self):

        self.assertEqual(
            settings.get_settings_status()[
                "storage_mode"
            ],
            "session_only"
        )

    def test_25_production_safety_flags(self):

        status = settings.get_settings_status()

        self.assertFalse(
            status["automatic_blocking"]
        )

        self.assertFalse(
            status["production_ready"]
        )

    def test_26_configuration_failure_blocks_backend(self):

        with patch(
            "utils.privacy_settings_manager."
            "load_privacy_config",
            side_effect=ValueError("Invalid policy")
        ):

            with patch(
                "utils.analysis_consent.analyze_message"
            ) as backend:

                with self.assertRaises(ValueError):

                    analysis.analyze_with_consent(
                        "Synthetic test", "SMS"
                    )

                backend.assert_not_called()

    def test_27_no_direct_backend_calls(self):

        for filename in [
            "app/main.py",
            "app/components/scanner.py"
        ]:

            tree = ast.parse(
                (BASE_DIR / filename).read_text()
            )

            for node in ast.walk(tree):

                if isinstance(node, ast.Call):

                    name = getattr(
                        node.func, "id",
                        getattr(node.func, "attr", "")
                    )

                    self.assertNotIn(
                        name,
                        {"analyze_message", "detect_scam"}
                    )

    def test_28_scanner_entry_consent_gate(self):

        tree = ast.parse(
            (
                BASE_DIR /
                "app/components/scanner.py"
            ).read_text()
        )

        function = next(
            node for node in tree.body
            if isinstance(node, ast.FunctionDef)
            and node.name == "render_scanner"
        )

        first = function.body[0]

        self.assertIsInstance(first, ast.If)

        self.assertEqual(
            ast.unparse(first.test),
            "not render_analysis_consent()"
        )

        self.assertIsInstance(
            first.body[0], ast.Return
        )

    def test_29_privacy_navigation_route(self):

        tree = ast.parse(
            (BASE_DIR / "app/main.py").read_text()
        )

        routes = [
            node for node in tree.body
            if isinstance(node, ast.If)
            and ast.unparse(node.test)
            == "selected_page == 'Privacy & Safety'"
        ]

        self.assertEqual(len(routes), 1)

        calls = [
            ast.unparse(node)
            for node in ast.walk(routes[0])
            if isinstance(node, ast.Call)
        ]

        self.assertIn(
            "render_privacy_settings()", calls
        )

        self.assertIn("st.stop()", calls)

    def test_30_privacy_dashboard_import(self):

        from components.privacy_settings import (
            render_privacy_settings
        )

        self.assertTrue(
            callable(render_privacy_settings)
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)
