import sys
import io
import json
import time
import unittest

from pathlib import Path
from collections import Counter
from datetime import datetime, timezone

BASE_DIR = Path(__file__).resolve().parents[1]

REPORT_DIR = (
    BASE_DIR
    / "reports"
    / "web_app"
    / "final_integration"
    / "regression"
)

REPORT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

EXPECTED_TESTS = 360

EXPECTED_SUITES = {
    "test_risk_engine": 32,
    "test_history_system": 15,
    "test_performance_dashboard": 25,
    "test_consent_manager": 15,
    "test_history_privacy": 15,
    "test_sensitive_data": 18,
    "test_url_safety": 20,
    "test_secure_export": 30,
    "test_privacy_settings": 30,
    "test_integrated_safety": 20,
    "test_risk_level_compatibility": 20,
    "test_privacy_leakage": 60,
    "test_safety_failures": 30,
    "test_end_to_end_safety": 30
}


def flatten_tests(suite):

    for item in suite:

        if isinstance(item, unittest.TestSuite):

            yield from flatten_tests(item)

        else:

            yield item


def main():

    loader = unittest.TestLoader()

    suite = loader.discover(
        start_dir=str(BASE_DIR / "tests"),
        pattern="test_*.py"
    )

    discovered = suite.countTestCases()

    inventory = Counter(
        test.id().split(".")[0]
        for test in flatten_tests(suite)
    )

    print("\n===== TEST INVENTORY =====")

    for name, count in sorted(
        inventory.items()
    ):

        print(f"{name}: {count}")

    print("\nExpected Tests:", EXPECTED_TESTS)
    print("Discovered Tests:", discovered)

    stream = io.StringIO()

    runner = unittest.TextTestRunner(
        stream=stream,
        verbosity=2
    )

    start = time.perf_counter()

    result = runner.run(suite)

    duration = time.perf_counter() - start

    failures = len(result.failures)
    errors = len(result.errors)
    skipped = len(result.skipped)

    expected_failures = len(
        result.expectedFailures
    )

    unexpected_successes = len(
        result.unexpectedSuccesses
    )

    passed = (
        result.testsRun
        - failures
        - errors
        - skipped
        - expected_failures
        - unexpected_successes
    )

    pass_rate = (
        passed / result.testsRun * 100
        if result.testsRun else 0
    )

    inventory_verified = (
        dict(inventory) == EXPECTED_SUITES
    )

    count_verified = (
        discovered == EXPECTED_TESTS
        and result.testsRun == EXPECTED_TESTS
    )

    regression_passed = (
        result.wasSuccessful()
        and count_verified
        and inventory_verified
        and skipped == 0
        and expected_failures == 0
        and unexpected_successes == 0
    )

    summary = {
        "project": "AI Scam Detector",
        "phase": "11.12",
        "step": "8",
        "test_type": "final_application_regression",
        "generated_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "expected_tests": EXPECTED_TESTS,
        "discovered_tests": discovered,
        "executed_tests": result.testsRun,
        "passed_tests": passed,
        "failures": failures,
        "errors": errors,
        "skipped_tests": skipped,
        "expected_failures": expected_failures,
        "unexpected_successes": unexpected_successes,
        "pass_rate_percent": round(
            pass_rate, 2
        ),
        "execution_time_seconds": round(
            duration, 4
        ),
        "test_inventory": dict(
            sorted(inventory.items())
        ),
        "test_count_verified": count_verified,
        "test_inventory_verified":
            inventory_verified,
        "regression_passed": regression_passed,
        "browser_level_testing": False,
        "production_ready": False,
        "deployment_mode": "research_prototype",
        "status": (
            "PASSED"
            if regression_passed
            else "FAILED"
        )
    }

    json_path = (
        REPORT_DIR
        / "final_safety_regression_summary.json"
    )

    txt_path = (
        REPORT_DIR
        / "final_safety_regression_report.txt"
    )

    json_path.write_text(
        json.dumps(summary, indent=4),
        encoding="utf-8"
    )

    txt_path.write_text(
        stream.getvalue()
        + "\n\n===== REGRESSION SUMMARY =====\n"
        + json.dumps(summary, indent=4),
        encoding="utf-8"
    )

    print(stream.getvalue())

    print("\n===== FINAL REGRESSION SUMMARY =====")

    print("Expected Tests:", EXPECTED_TESTS)
    print("Executed Tests:", result.testsRun)
    print("Passed:", passed)
    print("Failures:", failures)
    print("Errors:", errors)
    print("Skipped:", skipped)
    print("Pass Rate:", round(pass_rate, 2), "%")
    print("Execution Time:", round(duration, 4), "s")
    print("Test Count Verified:", count_verified)
    print("Test Inventory Verified:", inventory_verified)
    print("Regression Status:", summary["status"])

    print("\n===== GENERATED REPORTS =====")
    print(json_path)
    print(txt_path)

    return 0 if regression_passed else 1


if __name__ == "__main__":

    sys.exit(main())
