import ast
import sys
import unittest

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(BASE_DIR / "app"))

from utils.performance_loader import (
    check_performance_resources,
    load_risk_engine_performance,
    load_category_performance,
    discover_evaluation_graphs
)

from components.text_performance import (
    load_text_performance
)

from components.url_performance import (
    load_url_performance,
    validate_evaluation
)

from components.risk_performance import (
    load_combined_performance
)

from components.category_performance import (
    load_category_analysis
)

from components.performance import (
    render_performance
)


class TestPerformanceDashboard(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.resources = check_performance_resources()

        cls.risk = load_risk_engine_performance()

        cls.text = load_text_performance()

        cls.url = load_url_performance()

        cls.combined = load_combined_performance()

        cls.category = load_category_analysis()

        cls.main_source = (
            BASE_DIR / "app/main.py"
        ).read_text(encoding="utf-8")

        cls.main_tree = ast.parse(cls.main_source)

    # PERFORMANCE DATA LOADER

    def test_01_required_resources(self):

        self.assertEqual(
            self.resources["status"], "READY"
        )

        self.assertEqual(
            self.resources["missing_resources"], []
        )

    def test_02_risk_report_validation(self):

        self.assertEqual(
            self.risk["validation"]["validation_status"],
            "PASSED"
        )

    def test_03_category_report_loading(self):

        rows = load_category_performance()

        self.assertEqual(len(rows), 10)

    def test_04_evaluation_graphs(self):

        graphs = discover_evaluation_graphs()

        self.assertEqual(len(graphs), 6)

        for graph in graphs:

            self.assertTrue(graph.is_file())

            with graph.open("rb") as file:

                self.assertEqual(
                    file.read(8),
                    b"\x89PNG\r\n\x1a\n"
                )

    # TEXT AI PERFORMANCE

    def test_05_text_validation(self):

        self.assertEqual(
            self.text["validation_status"],
            "PASSED"
        )

    def test_06_ml_model_count(self):

        self.assertEqual(
            len(self.text["models"]), 3
        )

    def test_07_best_ml_model(self):

        best = max(
            self.text["models"],
            key=lambda row: row["F1 Score"]
        )

        self.assertEqual(
            best["model_id"], "linear_svm"
        )

    def test_08_lstm_training_history(self):

        self.assertEqual(
            len(self.text["training_history"]), 15
        )

        self.assertEqual(
            self.text["lstm_results"]["best_epoch"],
            6
        )

        best = max(
            self.text["training_history"],
            key=lambda row: row["val_f1"]
        )

        self.assertEqual(best["epoch"], 6)

    # URL AI PERFORMANCE

    def test_09_url_validation(self):

        self.assertEqual(
            self.url["validation_status"],
            "PASSED"
        )

    def test_10_independent_dataset(self):

        dataset = self.url["dataset"]

        self.assertEqual(
            dataset["total_samples"], 292
        )

        self.assertEqual(
            dataset["legitimate_candidates"]
            + dataset["phishing_samples"],
            dataset["total_samples"]
        )

    def test_11_url_confusion_matrix(self):

        row = self.url["independent"]["V2"]

        self.assertEqual(
            [
                row["true_negatives"],
                row["false_positives"],
                row["false_negatives"],
                row["true_positives"]
            ],
            [142, 101, 1, 48]
        )

    def test_12_url_model_improvement(self):

        v1 = self.url["independent"]["V1"]

        v2 = self.url["independent"]["V2"]

        self.assertGreater(
            v2["balanced_accuracy"],
            v1["balanced_accuracy"]
        )

        self.assertLess(
            v2["false_positive_rate"],
            v1["false_positive_rate"]
        )

    def test_13_feature_importance(self):

        for version in ("v1", "v2"):

            features = self.url[
                f"features_{version}"
            ]

            self.assertEqual(len(features), 25)

            self.assertAlmostEqual(
                sum(
                    row["importance"]
                    for row in features
                ),
                1.0,
                places=3
            )

    def test_14_invalid_url_metric_rejected(self):

        invalid = dict(
            self.url["independent"]["V2"]
        )

        invalid["accuracy"] = 1.5

        with self.assertRaises(ValueError):

            validate_evaluation(invalid)

    # COMBINED RISK ENGINE

    def test_15_combined_validation(self):

        self.assertEqual(
            self.combined["validation_status"],
            "PASSED"
        )

    def test_16_combined_metrics(self):

        metrics = self.combined["metrics"]

        self.assertAlmostEqual(
            metrics["accuracy_percent"], 82.0
        )

        self.assertAlmostEqual(
            metrics["f1_score_percent"], 80.43
        )

        self.assertEqual(
            metrics["correct_predictions"], 82
        )

    def test_17_error_rates(self):

        derived = self.combined["derived_metrics"]

        self.assertAlmostEqual(
            derived["false_positive_rate"], 10.0
        )

        self.assertAlmostEqual(
            derived["false_negative_rate"], 26.0
        )

    def test_18_recorded_regression_tests(self):

        tests = self.combined["automated_testing"]

        self.assertEqual(
            tests["total_tests"], 32
        )

        self.assertEqual(
            tests["passed"], 32
        )

    # CATEGORY ERROR ANALYSIS

    def test_19_category_validation(self):

        self.assertEqual(
            self.category["validation_status"],
            "PASSED"
        )

        self.assertEqual(
            self.category["category_count"], 10
        )

    def test_20_category_aggregate_counts(self):

        totals = self.category["totals"]

        self.assertEqual(
            totals["total_samples"], 100
        )

        self.assertEqual(
            totals["correct_predictions"], 82
        )

        self.assertEqual(
            totals["misclassifications"], 18
        )

    def test_21_category_error_distribution(self):

        totals = self.category["totals"]

        self.assertEqual(
            totals["false_positives"], 5
        )

        self.assertEqual(
            totals["false_negatives"], 13
        )

    def test_22_improvement_priority(self):

        self.assertEqual(
            self.category["priorities"][0]["category"],
            "financial_impersonation_scam"
        )

        self.assertEqual(
            self.category["near_threshold_errors"],
            7
        )

    # DASHBOARD AND NAVIGATION

    def test_23_dashboard_import(self):

        self.assertTrue(
            callable(render_performance)
        )

    def test_24_application_navigation(self):

        pages = [
            "Dashboard",
            "Scam Scanner",
            "Analysis History",
            "Model Performance",
            "About"
        ]

        for page in pages:

            routes = [
                node
                for node in self.main_tree.body
                if isinstance(node, ast.If)
                and ast.unparse(node.test)
                == f"selected_page == {page!r}"
            ]

            self.assertEqual(len(routes), 1)

            if page == "Model Performance":

                calls = [
                    ast.unparse(node.func)
                    for node in ast.walk(routes[0])
                    if isinstance(node, ast.Call)
                ]

                self.assertIn(
                    "render_performance", calls
                )

                self.assertIn("st.stop", calls)

    def test_25_research_safety_configuration(self):

        self.assertFalse(
            self.url["config"][
                "allow_automatic_blocking"
            ]
        )

        self.assertFalse(
            self.url["selection"][
                "production_ready"
            ]
        )

        self.assertFalse(
            self.url["selection"][
                "probability_calibrated"
            ]
        )

        self.assertTrue(
            self.url["selection"][
                "fresh_final_test_required"
            ]
        )

        self.assertFalse(
            self.combined["production_ready"]
        )

        self.assertFalse(
            self.combined[
                "real_world_accuracy_established"
            ]
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)
