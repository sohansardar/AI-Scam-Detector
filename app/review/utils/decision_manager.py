import csv
import re
import os
import tempfile

from pathlib import Path
from datetime import datetime, timezone

BASE = Path(__file__).resolve().parents[3]

REGISTRY = (
    BASE / "data/real_world_testing/metadata"
    / "manual_review/manual_review_registry.csv"
)

FIELDS = [
    "candidate_id",
    "source_id",
    "source_record_index",
    "group_id",
    "privacy_status",
    "privacy_issue_categories",
    "privacy_reviewer_id",
    "privacy_review_date_utc",
    "provisional_label",
    "verified_label",
    "label_confidence",
    "label_evidence_reference",
    "label_reviewer_id",
    "label_review_date_utc",
    "authenticity_status",
    "authenticity_evidence_reference",
    "usage_permission_status",
    "leakage_review_status",
    "final_decision",
    "decision_reason"
]

ALLOWED = {
    "privacy_status": {
        "PASS", "FAIL", "PENDING"
    },
    "verified_label": {
        "scam", "legitimate", "uncertain"
    },
    "label_confidence": {
        "HIGH", "MEDIUM", "LOW"
    },
    "authenticity_status": {
        "VERIFIED", "UNVERIFIED"
    },
    "usage_permission_status": {
        "VERIFIED", "PENDING", "DENIED"
    },
    "leakage_review_status": {
        "PASS", "FAIL", "PENDING"
    }
}

REFERENCE_FIELDS = [
    "privacy_reviewer_id",
    "label_reviewer_id",
    "label_evidence_reference",
    "authenticity_evidence_reference"
]


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def validate_reference(value):

    # Accept short opaque reference identifiers only.
    # Do not store raw messages or evidence content.

    return bool(
        re.fullmatch(
            r"[A-Za-z][A-Za-z0-9_-]{0,79}",
            value
        )
    )


def evaluate_decision(review):

    for field, allowed in ALLOWED.items():

        if review.get(field) not in allowed:
            raise ValueError(
                f"Invalid review field: {field}"
            )

    for field in REFERENCE_FIELDS:

        value = review.get(field, "")

        if value and not validate_reference(value):
            raise ValueError(
                f"Invalid reference: {field}"
            )

    if review["privacy_status"] == "FAIL":
        return "REJECT", "PRIVACY_FAILED"

    if review["usage_permission_status"] == "DENIED":
        return "REJECT", "PERMISSION_DENIED"

    if review["leakage_review_status"] == "FAIL":
        return "REJECT", "LEAKAGE_DETECTED"

    requirements = [
        (
            review["privacy_status"] == "PASS",
            "PRIVACY_PENDING"
        ),
        (
            review["verified_label"] in {
                "scam", "legitimate"
            },
            "LABEL_UNCERTAIN"
        ),
        (
            review["label_confidence"] == "HIGH",
            "CONFIDENCE_INSUFFICIENT"
        ),
        (
            bool(review.get("privacy_reviewer_id")),
            "PRIVACY_REVIEWER_MISSING"
        ),
        (
            bool(review.get("label_reviewer_id")),
            "LABEL_REVIEWER_MISSING"
        ),
        (
            bool(review.get("label_evidence_reference")),
            "LABEL_EVIDENCE_MISSING"
        ),
        (
            review["authenticity_status"] == "VERIFIED",
            "AUTHENTICITY_UNVERIFIED"
        ),
        (
            bool(review.get(
                "authenticity_evidence_reference"
            )),
            "AUTHENTICITY_EVIDENCE_MISSING"
        ),
        (
            review["usage_permission_status"] == "VERIFIED",
            "PERMISSION_PENDING"
        ),
        (
            review["leakage_review_status"] == "PASS",
            "LEAKAGE_UNRESOLVED"
        )
    ]

    for passed, reason in requirements:

        if not passed:
            return "HOLD", reason

    # Passing metadata checks does not independently
    # establish authenticity or ground truth.

    return "ACCEPT", "REVIEW_CRITERIA_SATISFIED"


def read_registry(path=REGISTRY):

    with Path(path).open(
        encoding="utf-8",
        newline=""
    ) as f:

        reader = csv.DictReader(f)

        if reader.fieldnames != FIELDS:
            raise RuntimeError(
                "Registry schema mismatch."
            )

        rows = list(reader)

    ids = [row["candidate_id"] for row in rows]

    if len(ids) != len(set(ids)):
        raise RuntimeError(
            "Duplicate registry candidate IDs."
        )

    return rows


def save_review(candidate, review, path=REGISTRY):

    path = Path(path)

    candidate_id = candidate["candidate_id"]
    position = int(candidate["candidate_position"])

    if not 0 <= position < 495:
        raise ValueError("Invalid candidate position.")

    if candidate_id != f"SRC001-C{position:06d}":
        raise ValueError("Invalid candidate ID.")

    if candidate["source_id"] != "SRC001":
        raise ValueError("Invalid source ID.")

    if candidate["group_id"] != f"SRC001-G{position:06d}":
        raise ValueError("Invalid group ID.")

    if candidate["provisional_label"] not in {
        "scam", "legitimate", "uncertain"
    }:
        raise ValueError("Invalid provisional label.")

    decision, reason = evaluate_decision(review)

    categories = review.get(
        "privacy_issue_categories", []
    )

    allowed_categories = {
        "NAME", "ADDRESS", "PHONE", "EMAIL",
        "CREDENTIAL", "FINANCIAL_IDENTIFIER",
        "URL", "OTHER"
    }

    if not isinstance(categories, list):
        raise ValueError("Invalid privacy categories.")

    if not set(categories).issubset(
        allowed_categories
    ):
        raise ValueError("Unknown privacy category.")

    row = {field: "" for field in FIELDS}

    row.update({
        "candidate_id": candidate_id,
        "source_id": candidate["source_id"],

        # Original archive row index is not yet available.
        "source_record_index": "",

        "group_id": candidate["group_id"],
        "provisional_label":
            candidate["provisional_label"],

        "privacy_issue_categories":
            "|".join(sorted(set(categories))),

        "final_decision": decision,
        "decision_reason": reason
    })

    for field in ALLOWED:
        row[field] = review[field]

    for field in REFERENCE_FIELDS:
        row[field] = review.get(field, "")

    if row["privacy_status"] != "PENDING":
        row["privacy_review_date_utc"] = utc_now()

    if row["label_reviewer_id"]:
        row["label_review_date_utc"] = utc_now()

    rows = read_registry(path)

    rows = [
        existing for existing in rows
        if existing["candidate_id"] != candidate_id
    ]

    rows.append(row)

    # Atomic replacement reduces partial-write risk.
    # Use only one review session at a time.

    fd, temporary = tempfile.mkstemp(
        prefix=".review_",
        suffix=".csv",
        dir=path.parent
    )

    try:
        with os.fdopen(
            fd, "w",
            encoding="utf-8",
            newline=""
        ) as f:

            writer = csv.DictWriter(
                f, fieldnames=FIELDS
            )

            writer.writeheader()
            writer.writerows(rows)

            f.flush()
            os.fsync(f.fileno())

        os.replace(temporary, path)

    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)

    return {
        "candidate_id": candidate_id,
        "final_decision": decision,
        "decision_reason": reason
    }


def review_summary(path=REGISTRY):

    rows = read_registry(path)

    return {
        "reviewed_candidates": len(rows),
        "accepted": sum(
            x["final_decision"] == "ACCEPT"
            for x in rows
        ),
        "rejected": sum(
            x["final_decision"] == "REJECT"
            for x in rows
        ),
        "held": sum(
            x["final_decision"] == "HOLD"
            for x in rows
        )
    }
