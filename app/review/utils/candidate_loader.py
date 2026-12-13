import io
import re
import json
import runpy
import hashlib
import contextlib

from pathlib import Path
from collections import Counter

BASE = Path(__file__).resolve().parents[3]

REPORT_DIR = (
    BASE / "reports/real_world_testing/dataset"
)

SOURCE_REPORT = (
    REPORT_DIR / "consolidated_text_candidates_report.json"
)

POLICY_FILE = (
    BASE / "data/real_world_testing/metadata"
    / "manual_review/manual_review_policy.json"
)

PATTERNS = [
    (
        "URL",
        r"(?i)\b(?:https?://|www\.)[^\s<>]+"
    ),
    (
        "EMAIL",
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
    ),
    (
        "CREDENTIAL",
        r"(?i)\b(?:password|passwd|pwd|otp|pin|passcode)"
        r"\s*(?:is\s+|[:=]\s*)?\S+"
    ),
    (
        "PHONE_OR_ACCOUNT",
        r"(?<!\w)(?:\+?\d[\d ()-]{7,19}\d)(?!\w)"
    ),
    (
        "NUMERIC_IDENTIFIER",
        r"\b\d{4,}\b"
    ),
    (
        "DOMAIN",
        r"(?i)\b(?:[a-z0-9-]+\.)+[a-z]{2,24}\b"
    )
]


def mask_message(message):

    masked = str(message)
    detected = set()

    for category, pattern in PATTERNS:

        masked, count = re.subn(
            pattern,
            f"[{category}]",
            masked
        )

        if count:
            detected.add(category)

    return masked, sorted(detected)


def load_candidates():

    source_bytes = SOURCE_REPORT.read_bytes()

    source = json.loads(source_bytes)

    policy = json.loads(
        POLICY_FILE.read_text(encoding="utf-8")
    )

    source_hash = hashlib.sha256(
        source_bytes
    ).hexdigest()

    if source_hash != policy["source_report_sha256"]:
        raise RuntimeError(
            "Source report integrity mismatch."
        )

    if source["passed_checks"] != source["total_checks"]:
        raise RuntimeError(
            "Consolidation verification failed."
        )

    # Reproduce candidate selection in memory.
    # Preserve existing aggregate report bytes.

    report_paths = [
        SOURCE_REPORT,
        REPORT_DIR / "cross_dataset_leakage_report.json"
    ]

    originals = {
        path: path.read_bytes()
        for path in report_paths
    }

    try:
        with contextlib.redirect_stdout(io.StringIO()):

            state = runpy.run_path(
                str(
                    BASE
                    / "src/consolidate_text_candidates.py"
                )
            )
    finally:
        for path, content in originals.items():
            if path.read_bytes() != content:
                path.write_bytes(content)

    final = state["final"]

    if len(final) != source["selected_representatives"]:
        raise RuntimeError(
            "Candidate count mismatch."
        )

    queue = []

    for index, row in final.iterrows():

        masked, categories = mask_message(
            row["text"]
        )

        candidate_id = f"SRC001-C{int(index):06d}"

        queue.append({
            "candidate_id": candidate_id,
            "source_id": "SRC001",
            "candidate_position": int(index),
            "group_id": f"SRC001-G{int(index):06d}",
            "masked_message": masked,
            "provisional_label":
                str(row["provisional_label"]),
            "masking_categories": categories,
            "privacy_status": "PENDING",
            "label_review_status": "PENDING",
            "final_decision": "HOLD"
        })

    counts = dict(Counter(
        item["provisional_label"]
        for item in queue
    ))

    if counts != source["provisional_label_counts"]:
        raise RuntimeError(
            "Candidate label distribution mismatch."
        )

    if len({
        item["candidate_id"] for item in queue
    }) != len(queue):
        raise RuntimeError(
            "Duplicate candidate ID."
        )

    return queue
