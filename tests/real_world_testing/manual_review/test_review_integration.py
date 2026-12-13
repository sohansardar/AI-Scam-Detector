import sys
import csv
import json
import hashlib
import tempfile

from pathlib import Path
from collections import Counter
from datetime import datetime, timezone

BASE = Path(__file__).resolve().parents[3]

sys.path.insert(0, str(BASE / "app"))

from review.utils.candidate_loader import (
    load_candidates
)

from review.utils.decision_manager import (
    REGISTRY,
    FIELDS,
    read_registry,
    save_review,
    evaluate_decision,
    review_summary
)

REPORT_DIR = (
    BASE / "reports/real_world_testing/manual_review"
)

POLICY = (
    BASE / "data/real_world_testing/metadata"
    / "manual_review/manual_review_policy.json"
)

SOURCE_REPORT = (
    BASE / "reports/real_world_testing/dataset"
    / "consolidated_text_candidates_report.json"
)

def checksum(path):
    return hashlib.sha256(
        path.read_bytes()
    ).hexdigest()


protected_files = [
    REGISTRY,
    POLICY,
    SOURCE_REPORT,
    BASE / "models/best_model.pkl",
    BASE / "models/phishing_url_model_v2.pkl"
]

before = {
    path: checksum(path)
    for path in protected_files
}

policy = json.loads(
    POLICY.read_text(encoding="utf-8")
)

print("===== REVIEW CONSOLE INTEGRATION TEST =====")

queue = load_candidates()

candidate_map = {
    item["candidate_id"]: item
    for item in queue
}

counts = Counter(
    item["provisional_label"]
    for item in queue
)

checks = {
    "source_integrity_verified":
        checksum(SOURCE_REPORT)
        == policy["source_report_sha256"],

    "candidate_count_valid":
        len(queue) == 423,

    "candidate_ids_unique":
        len(candidate_map) == 423,

    "legitimate_count_valid":
        counts["legitimate"] == 249,

    "scam_count_valid":
        counts["scam"] == 110,

    "uncertain_count_valid":
        counts["uncertain"] == 64,

    "raw_message_fields_excluded":
        all(
            "text" not in item
            and "message" not in item
            for item in queue
        ),

    "masked_preview_available":
        all(
            isinstance(item["masked_message"], str)
            for item in queue
        ),

    "default_privacy_pending":
        all(
            item["privacy_status"] == "PENDING"
            for item in queue
        ),

    "default_decision_hold":
        all(
            item["final_decision"] == "HOLD"
            for item in queue
        )
}

review = {
    "privacy_status": "PENDING",
    "verified_label": "uncertain",
    "label_confidence": "LOW",
    "privacy_reviewer_id": "",
    "label_reviewer_id": "",
    "label_evidence_reference": "",
    "authenticity_status": "UNVERIFIED",
    "authenticity_evidence_reference": "",
    "usage_permission_status": "PENDING",
    "leakage_review_status": "PENDING",
    "privacy_issue_categories": []
}

decision, reason = evaluate_decision(review)

checks["default_review_held"] = (
    decision == "HOLD"
)

with tempfile.TemporaryDirectory() as directory:

    path = Path(directory) / "registry.csv"

    with path.open(
        "w", encoding="utf-8", newline=""
    ) as f:
        csv.DictWriter(
            f, fieldnames=FIELDS
        ).writeheader()

    for candidate in queue:
        save_review(candidate, review, path)

    rows = read_registry(path)
    summary = review_summary(path)

    checks["all_candidates_recorded"] = (
        len(rows) == 423
    )

    checks["registry_membership_valid"] = (
        {row["candidate_id"] for row in rows}
        == set(candidate_map)
    )

    checks["all_default_reviews_held"] = (
        summary["held"] == 423
    )

    checks["no_candidates_accepted"] = (
        summary["accepted"] == 0
    )

    checks["registry_schema_valid"] = (
        all(list(row.keys()) == FIELDS
            for row in rows)
    )

    checks["raw_preview_columns_excluded"] = (
        all(
            "masked_message" not in row
            and "text" not in row
            and "message" not in row
            for row in rows
        )
    )

    checks["source_indices_not_fabricated"] = (
        all(
            row["source_record_index"] == ""
            for row in rows
        )
    )

    save_review(
        queue[0],
        {
            **review,
            "privacy_status": "FAIL"
        },
        path
    )

    summary = review_summary(path)

    checks["privacy_failure_rejected"] = (
        summary["rejected"] == 1
    )

    checks["update_no_duplicate"] = (
        summary["reviewed_candidates"] == 423
    )

    checks["updated_summary_valid"] = (
        summary["held"] == 422
        and summary["accepted"] == 0
    )

    checks["temporary_registry_only"] = (
        path.resolve() != REGISTRY.resolve()
    )

checks["actual_registry_unchanged"] = (
    checksum(REGISTRY) == before[REGISTRY]
)

checks["protected_files_unchanged"] = all(
    checksum(path) == digest
    for path, digest in before.items()
)

checks["actual_registry_membership_valid"] = all(
    row["candidate_id"] in candidate_map
    for row in read_registry()
)

print("\n===== INTEGRATION VERIFICATION =====")

for name, result in checks.items():
    print(
        "[PASS]" if result else "[FAIL]",
        name
    )

passed = sum(checks.values())

report = {
    "project": "AI Scam Detector",
    "phase": "12.2",
    "step": "12.2.4.15.8",
    "generated_at_utc":
        datetime.now(timezone.utc).isoformat(),

    "loaded_candidates": len(queue),
    "temporary_registry_candidates": 423,
    "total_checks": len(checks),
    "passed_checks": passed,
    "failed_checks": len(checks) - passed,
    "checks": checks,

    "actual_registry_unchanged":
        checks["actual_registry_unchanged"],

    "protected_files_unchanged":
        checks["protected_files_unchanged"],

    "synthetic_review_decisions_only": True,
    "live_browser_safety_verified": False,
    "manual_privacy_review_completed": False,
    "independent_labels_verified": False,
    "eligible_samples_verified": 0,
    "production_ready": False,

    "status": (
        "INTEGRATION_TEST_PASSED"
        if all(checks.values())
        else "INTEGRATION_TEST_FAILED"
    )
}

output = (
    REPORT_DIR
    / "review_integration_verification.json"
)

output.write_text(
    json.dumps(report, indent=4),
    encoding="utf-8"
)

print("\n===== FINAL INTEGRATION SUMMARY =====")
print("Loaded Candidates:", len(queue))
print("Temporary Registry Candidates: 423")
print("Total Checks:", len(checks))
print("Passed Checks:", passed)
print("Failed Checks:", len(checks) - passed)
print("Actual Registry Unchanged:",
      checks["actual_registry_unchanged"])
print("Protected Files Unchanged:",
      checks["protected_files_unchanged"])
print("Eligible Samples Verified: 0")
print("Status:", report["status"])
print("Report:", output)

if not all(checks.values()):
    raise SystemExit(1)
