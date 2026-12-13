import sys
import csv
import json
import hashlib
import tempfile

from pathlib import Path
from datetime import datetime, timezone

BASE = Path(__file__).resolve().parents[3]

sys.path.insert(0, str(BASE / "app"))

from review.utils.decision_manager import (
    FIELDS,
    REGISTRY,
    evaluate_decision,
    save_review,
    read_registry,
    review_summary
)

original_hash = hashlib.sha256(
    REGISTRY.read_bytes()
).hexdigest()

valid = {
    "privacy_status": "PASS",
    "verified_label": "scam",
    "label_confidence": "HIGH",
    "privacy_reviewer_id": "TEST_REVIEWER_A",
    "label_reviewer_id": "TEST_REVIEWER_B",
    "label_evidence_reference": "TEST_EVIDENCE_001",
    "authenticity_status": "VERIFIED",
    "authenticity_evidence_reference": "TEST_AUTH_001",
    "usage_permission_status": "VERIFIED",
    "leakage_review_status": "PASS",
    "privacy_issue_categories": []
}

cases = [
    ("valid_review", {}, "ACCEPT"),

    ("privacy_failed",
     {"privacy_status": "FAIL"}, "REJECT"),

    ("privacy_pending",
     {"privacy_status": "PENDING"}, "HOLD"),

    ("uncertain_label",
     {"verified_label": "uncertain"}, "HOLD"),

    ("medium_confidence",
     {"label_confidence": "MEDIUM"}, "HOLD"),

    ("low_confidence",
     {"label_confidence": "LOW"}, "HOLD"),

    ("missing_privacy_reviewer",
     {"privacy_reviewer_id": ""}, "HOLD"),

    ("missing_label_reviewer",
     {"label_reviewer_id": ""}, "HOLD"),

    ("missing_label_evidence",
     {"label_evidence_reference": ""}, "HOLD"),

    ("unverified_authenticity",
     {"authenticity_status": "UNVERIFIED"}, "HOLD"),

    ("missing_authenticity_evidence",
     {"authenticity_evidence_reference": ""}, "HOLD"),

    ("permission_pending",
     {"usage_permission_status": "PENDING"}, "HOLD"),

    ("permission_denied",
     {"usage_permission_status": "DENIED"}, "REJECT"),

    ("leakage_pending",
     {"leakage_review_status": "PENDING"}, "HOLD"),

    ("leakage_failed",
     {"leakage_review_status": "FAIL"}, "REJECT")
]

checks = {}

for name, changes, expected in cases:

    review = {**valid, **changes}

    decision, reason = evaluate_decision(review)

    checks[name] = decision == expected


def raises_value_error(function):

    try:
        function()
    except ValueError:
        return True

    return False


checks["invalid_status_rejected"] = raises_value_error(
    lambda: evaluate_decision({
        **valid,
        "privacy_status": "UNKNOWN"
    })
)

checks["unsafe_reference_rejected"] = raises_value_error(
    lambda: evaluate_decision({
        **valid,
        "label_evidence_reference": "=INVALID()"
    })
)

candidate = {
    "candidate_id": "SRC001-C000001",
    "candidate_position": 1,
    "source_id": "SRC001",
    "group_id": "SRC001-G000001",
    "provisional_label": "scam",
    "masked_message": "Synthetic test message"
}

with tempfile.TemporaryDirectory() as directory:

    path = Path(directory) / "test_registry.csv"

    with path.open(
        "w", encoding="utf-8", newline=""
    ) as f:

        csv.DictWriter(
            f, fieldnames=FIELDS
        ).writeheader()

    result = save_review(
        candidate, valid, path
    )

    rows = read_registry(path)

    checks["registry_save_success"] = (
        len(rows) == 1
        and result["final_decision"] == "ACCEPT"
    )

    checks["raw_message_not_stored"] = (
        "Synthetic test message"
        not in path.read_text(encoding="utf-8")
    )

    checks["registry_schema_valid"] = (
        list(rows[0].keys()) == FIELDS
    )

    checks["source_index_not_fabricated"] = (
        rows[0]["source_record_index"] == ""
    )

    save_review(
        candidate,
        {
            **valid,
            "privacy_status": "PENDING"
        },
        path
    )

    rows = read_registry(path)

    checks["existing_decision_updated"] = (
        len(rows) == 1
        and rows[0]["final_decision"] == "HOLD"
    )

    summary = review_summary(path)

    checks["review_summary_valid"] = (
        summary["reviewed_candidates"] == 1
        and summary["held"] == 1
        and summary["accepted"] == 0
    )

    checks["invalid_candidate_rejected"] = (
        raises_value_error(
            lambda: save_review(
                {
                    **candidate,
                    "candidate_id": "INVALID"
                },
                valid,
                path
            )
        )
    )

checks["actual_registry_unchanged"] = (
    hashlib.sha256(
        REGISTRY.read_bytes()
    ).hexdigest() == original_hash
)

print("===== REVIEW DECISION ENGINE VERIFICATION =====")

for name, result in checks.items():
    print("[PASS]" if result else "[FAIL]", name)

passed = sum(checks.values())

report = {
    "project": "AI Scam Detector",
    "phase": "12.2",
    "step": "12.2.4.15.6",
    "generated_at_utc":
        datetime.now(timezone.utc).isoformat(),

    "total_checks": len(checks),
    "passed_checks": passed,
    "failed_checks": len(checks) - passed,
    "checks": checks,

    "synthetic_test_metadata_only": True,
    "actual_registry_unchanged":
        checks["actual_registry_unchanged"],

    "independent_labels_verified": False,
    "evidence_content_verified": False,
    "manual_privacy_review_completed": False,
    "eligible_samples_verified": 0,
    "production_ready": False,

    "status": (
        "DECISION_ENGINE_READY"
        if all(checks.values())
        else "VERIFICATION_FAILED"
    )
}

output = (
    BASE / "reports/real_world_testing/manual_review"
    / "decision_manager_verification.json"
)

output.write_text(
    json.dumps(report, indent=4),
    encoding="utf-8"
)

print("\n===== FINAL VERIFICATION SUMMARY =====")
print("Total Checks:", len(checks))
print("Passed Checks:", passed)
print("Failed Checks:", len(checks) - passed)
print("Actual Registry Unchanged:",
      checks["actual_registry_unchanged"])
print("Eligible Samples Verified: 0")
print("Status:", report["status"])
print("Report:", output)

if not all(checks.values()):
    raise SystemExit(1)
