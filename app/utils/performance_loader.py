import csv
import json
import math

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]

REPORTS_DIR = BASE_DIR / "reports"

RISK_REPORT_DIR = (
    REPORTS_DIR
    / "risk_analysis"
    / "final_evaluation"
)

RISK_REPORT_FILE = (
    RISK_REPORT_DIR
    / "final_risk_evaluation.json"
)

CATEGORY_REPORT_FILE = (
    RISK_REPORT_DIR
    / "category_performance.csv"
)

PREDICTIONS_FILE = (
    RISK_REPORT_DIR
    / "risk_evaluation_predictions.csv"
)

GRAPHS_DIR = RISK_REPORT_DIR / "graphs"

LOADER_VERSION = "1.0"

METRIC_FIELDS = (
    "accuracy_percent",
    "precision_percent",
    "recall_percent",
    "f1_score_percent",
    "specificity_percent"
)

MATRIX_FIELDS = (
    "true_negatives",
    "false_positives",
    "false_negatives",
    "true_positives"
)


def load_json_report(path):

    path = Path(path)

    if not path.is_file():
        raise FileNotFoundError(
            f"Report not found: {path.name}"
        )

    with path.open(
        "r", encoding="utf-8"
    ) as file:

        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError(
            "Invalid JSON report structure."
        )

    return data


def load_csv_report(path):

    path = Path(path)

    if not path.is_file():
        raise FileNotFoundError(
            f"CSV report not found: {path.name}"
        )

    with path.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        return list(reader)


def validate_percentage(value, name):

    if isinstance(value, bool):
        raise ValueError(f"Invalid metric: {name}")

    if not isinstance(value, (int, float)):
        raise ValueError(f"Invalid metric: {name}")

    if not math.isfinite(value):
        raise ValueError(f"Non-finite metric: {name}")

    if not 0 <= value <= 100:
        raise ValueError(
            f"Metric outside valid range: {name}"
        )

    return float(value)


def percentage(numerator, denominator):

    if denominator == 0:
        raise ValueError(
            "Undefined evaluation metric."
        )

    return numerator / denominator * 100


def validate_risk_report(report):

    metrics = report["system_performance"]
    matrix = report["confusion_matrix"]

    for name in METRIC_FIELDS:

        validate_percentage(
            metrics[name], name
        )

    for name in MATRIX_FIELDS:

        value = matrix[name]

        if type(value) is not int or value < 0:
            raise ValueError(
                f"Invalid confusion matrix value: {name}"
            )

    tn = matrix["true_negatives"]
    fp = matrix["false_positives"]
    fn = matrix["false_negatives"]
    tp = matrix["true_positives"]

    total = tn + fp + fn + tp

    if total <= 0:
        raise ValueError(
            "Evaluation dataset is empty."
        )

    expected_metrics = {
        "accuracy_percent":
            percentage(tp + tn, total),

        "precision_percent":
            percentage(tp, tp + fp),

        "recall_percent":
            percentage(tp, tp + fn),

        "f1_score_percent":
            percentage(2 * tp, 2 * tp + fp + fn),

        "specificity_percent":
            percentage(tn, tn + fp)
    }

    for name, expected in expected_metrics.items():

        actual = float(metrics[name])

        if abs(actual - expected) > 0.02:

            raise ValueError(
                f"Metric consistency failed: {name}"
            )

    dataset = report["dataset_quality"]

    if total != dataset["total_samples"]:
        raise ValueError(
            "Dataset sample count mismatch."
        )

    if tp + fn != dataset["scam_samples"]:
        raise ValueError(
            "Scam sample count mismatch."
        )

    if tn + fp != dataset["legitimate_samples"]:
        raise ValueError(
            "Legitimate sample count mismatch."
        )

    if metrics["correct_predictions"] != tp + tn:
        raise ValueError(
            "Correct prediction count mismatch."
        )

    if metrics["incorrect_predictions"] != fp + fn:
        raise ValueError(
            "Incorrect prediction count mismatch."
        )

    return {
        "validation_status": "PASSED",
        "metrics_verified": len(METRIC_FIELDS),
        "total_samples": total,
        "correct_predictions": tp + tn,
        "incorrect_predictions": fp + fn
    }


def load_risk_engine_performance():

    report = load_json_report(
        RISK_REPORT_FILE
    )

    validation = validate_risk_report(
        report
    )

    return {
        "model_name": "Combined Risk Engine",

        "dataset_type": report.get(
            "dataset_type"
        ),

        "metrics": report[
            "system_performance"
        ],

        "confusion_matrix": report[
            "confusion_matrix"
        ],

        "dataset_quality": report[
            "dataset_quality"
        ],

        "automated_testing": report[
            "automated_testing"
        ],

        "error_analysis": report[
            "error_analysis"
        ],

        "classification_threshold": report.get(
            "classification_threshold"
        ),

        "elevated_url_warning_override": report.get(
            "elevated_url_warning_override"
        ),

        "real_world_accuracy_established": report.get(
            "real_world_accuracy_established"
        ),

        "independently_verified_labels": report.get(
            "independently_verified_labels"
        ),

        "production_ready": report.get(
            "production_ready"
        ),

        "validation": validation,

        "source_file": str(
            RISK_REPORT_FILE.relative_to(BASE_DIR)
        )
    }


def load_category_performance():

    return load_csv_report(
        CATEGORY_REPORT_FILE
    )


def discover_evaluation_graphs():

    if not GRAPHS_DIR.is_dir():
        return []

    return sorted(
        GRAPHS_DIR.glob("*.png")
    )


def discover_performance_reports():

    if not REPORTS_DIR.is_dir():
        return []

    reports = []

    for path in sorted(REPORTS_DIR.rglob("*")):

        if (
            path.is_file()
            and path.suffix.lower()
            in {".json", ".csv", ".txt"}
        ):

            reports.append({
                "file_name": path.name,

                "relative_path": str(
                    path.relative_to(BASE_DIR)
                ),

                "size_bytes": path.stat().st_size,

                "file_type": path.suffix.lower()
            })

    return reports


def check_performance_resources():

    required = {
        "risk_engine_report": RISK_REPORT_FILE,
        "category_report": CATEGORY_REPORT_FILE,
        "prediction_report": PREDICTIONS_FILE
    }

    resources = {
        name: path.is_file()
        for name, path in required.items()
    }

    graphs = discover_evaluation_graphs()

    return {
        "loader_version": LOADER_VERSION,

        "required_resources": resources,

        "missing_resources": [
            name for name, available
            in resources.items()
            if not available
        ],

        "available_graphs": len(graphs),

        "available_report_files": len(
            discover_performance_reports()
        ),

        "status": (
            "READY"
            if all(resources.values())
            else "INCOMPLETE"
        )
    }


if __name__ == "__main__":

    print("\n===== PERFORMANCE DATA LOADER =====")

    resources = check_performance_resources()

    print(
        "Loader Version:",
        resources["loader_version"]
    )

    print(
        "Resource Status:",
        resources["status"]
    )

    print(
        "Missing Resources:",
        resources["missing_resources"]
    )

    print(
        "Available Reports:",
        resources["available_report_files"]
    )

    print(
        "Available Graphs:",
        resources["available_graphs"]
    )

    if resources["status"] != "READY":
        raise SystemExit(
            "Required resources are missing."
        )

    data = load_risk_engine_performance()

    print("\n===== RISK ENGINE METRICS =====")

    for name in METRIC_FIELDS:

        print(
            name, ":",
            data["metrics"][name]
        )

    print("\n===== DATA VALIDATION =====")

    for key, value in data["validation"].items():
        print(key, ":", value)

    categories = load_category_performance()

    print(
        "\nCategory Records:",
        len(categories)
    )

    if categories:

        print(
            "Category CSV Columns:",
            list(categories[0].keys())
        )

    print("\n===== AVAILABLE GRAPHS =====")

    for graph in discover_evaluation_graphs():
        print(graph.name)

    print("\n===== REPORT FILE INVENTORY =====")

    for report in discover_performance_reports():
        print(report["relative_path"])

    print("\nPerformance Data Loader: SUCCESSFUL")
    print("Production Ready:", data["production_ready"])
