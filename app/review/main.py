import sys
from pathlib import Path

import streamlit as st

BASE = Path(__file__).resolve().parents[2]

sys.path.insert(0, str(BASE / "app"))

from review.utils.candidate_loader import load_candidates
from review.utils.decision_manager import (
    read_registry,
    save_review,
    evaluate_decision,
    review_summary
)

st.set_page_config(
    page_title="AI Scam Detector - Review Console",
    page_icon="🛡️",
    layout="wide"
)

st.title("AI Scam Detector")
st.subheader("Privacy-Protected Manual Review Console")

st.caption(
    "Phase 12 - Real-Life Testing | Research Prototype"
)

st.warning(
    "Automated masking is incomplete. Messages may still "
    "contain sensitive information. Do not copy, share, "
    "or visit suspicious links. Review locally only."
)

consent = st.checkbox(
    "I am authorized to review this dataset and "
    "will follow the privacy and research policy."
)

if not consent:
    st.info("Confirm authorization to continue.")
    st.stop()

if "review_queue" not in st.session_state:

    try:
        with st.spinner("Loading candidate queue..."):

            st.session_state.review_queue = (
                load_candidates()
            )

    except (Exception, SystemExit):
        st.error(
            "Candidate loading failed. "
            "Verify source integrity and prerequisites."
        )
        st.stop()

queue = st.session_state.review_queue

if not queue:
    st.error("Candidate queue is empty.")
    st.stop()

candidate_map = {
    item["candidate_id"]: item
    for item in queue
}

try:
    rows = read_registry()
    summary = review_summary()

except Exception:
    st.error("Review registry could not be loaded.")
    st.stop()

if any(
    row["candidate_id"] not in candidate_map
    for row in rows
):
    st.error("Registry contains unknown candidate IDs.")
    st.stop()

registry_map = {
    row["candidate_id"]: row
    for row in rows
}

total = len(queue)
reviewed = summary["reviewed_candidates"]
pending = total - reviewed

cols = st.columns(3)

cols[0].metric("Total Candidates", total)
cols[1].metric("Recorded Reviews", reviewed)
cols[2].metric("Not Yet Reviewed", pending)

cols = st.columns(3)

cols[0].metric(
    "Acceptance Metadata",
    summary["accepted"]
)

cols[1].metric(
    "Rejected",
    summary["rejected"]
)

cols[2].metric(
    "Held",
    summary["held"]
)

st.progress(reviewed / total)

st.caption(
    f"Review records: {reviewed}/{total} "
    f"({reviewed / total * 100:.2f}%)"
)

st.info(
    "A recorded review or ACCEPT status does not "
    "independently establish verified ground truth."
)

st.divider()

if "candidate_index" not in st.session_state:
    st.session_state.candidate_index = 0


def move_candidate(offset):

    current = st.session_state.candidate_index

    st.session_state.candidate_index = max(
        0,
        min(total - 1, current + offset)
    )


nav = st.columns([1, 2, 1])

nav[0].button(
    "Previous Candidate",
    on_click=move_candidate,
    args=(-1,),
    disabled=st.session_state.candidate_index == 0
)

nav[2].button(
    "Next Candidate",
    on_click=move_candidate,
    args=(1,),
    disabled=(
        st.session_state.candidate_index
        == total - 1
    )
)

index = st.session_state.candidate_index

candidate = queue[index]
candidate_id = candidate["candidate_id"]

existing = registry_map.get(candidate_id, {})

nav[1].write(
    f"Candidate {index + 1} of {total}"
)

st.subheader(candidate_id)

st.caption(
    "Existing decision: "
    + existing.get("final_decision", "NOT REVIEWED")
)

show_preview = st.checkbox(
    "Reveal privacy-masked preview locally",
    key=f"preview_{candidate_id}"
)

if show_preview:

    st.text(candidate["masked_message"])

    categories = candidate["masking_categories"]

    st.caption(
        "Detected masking categories: "
        + (
            ", ".join(categories)
            if categories
            else "None detected"
        )
    )

    st.warning(
        "No detected masking category does not "
        "mean the message is anonymous."
    )

st.divider()


def choice_index(field, options, default):

    value = existing.get(field, default)

    if value not in options:
        value = default

    return options.index(value)


with st.form(f"review_form_{candidate_id}"):

    st.subheader("Privacy Review")

    options = ["PENDING", "PASS", "FAIL"]

    privacy = st.selectbox(
        "Privacy Status",
        options,
        index=choice_index(
            "privacy_status", options, "PENDING"
        )
    )

    issues = st.multiselect(
        "Privacy Issue Categories",
        [
            "NAME", "ADDRESS", "PHONE", "EMAIL",
            "CREDENTIAL", "FINANCIAL_IDENTIFIER",
            "URL", "OTHER"
        ],
        default=[
            value
            for value in existing.get(
                "privacy_issue_categories", ""
            ).split("|")
            if value
        ]
    )

    privacy_reviewer = st.text_input(
        "Privacy Reviewer ID",
        value=existing.get(
            "privacy_reviewer_id", ""
        ),
        max_chars=80
    )

    st.subheader("Independent Label Review")

    options = ["uncertain", "legitimate", "scam"]

    label = st.selectbox(
        "Reviewed Label",
        options,
        index=choice_index(
            "verified_label", options, "uncertain"
        )
    )

    options = ["LOW", "MEDIUM", "HIGH"]

    confidence = st.selectbox(
        "Label Confidence",
        options,
        index=choice_index(
            "label_confidence", options, "LOW"
        )
    )

    label_reviewer = st.text_input(
        "Label Reviewer ID",
        value=existing.get(
            "label_reviewer_id", ""
        ),
        max_chars=80
    )

    label_evidence = st.text_input(
        "Label Evidence Reference ID",
        value=existing.get(
            "label_evidence_reference", ""
        ),
        max_chars=80
    )

    st.subheader("Authenticity and Permission")

    options = ["UNVERIFIED", "VERIFIED"]

    authenticity = st.selectbox(
        "Authenticity Status",
        options,
        index=choice_index(
            "authenticity_status",
            options,
            "UNVERIFIED"
        )
    )

    authenticity_evidence = st.text_input(
        "Authenticity Evidence Reference ID",
        value=existing.get(
            "authenticity_evidence_reference", ""
        ),
        max_chars=80
    )

    options = ["PENDING", "VERIFIED", "DENIED"]

    permission = st.selectbox(
        "Usage Permission",
        options,
        index=choice_index(
            "usage_permission_status",
            options,
            "PENDING"
        )
    )

    options = ["PENDING", "PASS", "FAIL"]

    leakage = st.selectbox(
        "Leakage Review Status",
        options,
        index=choice_index(
            "leakage_review_status",
            options,
            "PENDING"
        )
    )

    st.caption(
        "Use opaque reference IDs only. "
        "Never enter personal details, raw messages, "
        "credentials, or suspicious URLs."
    )

    confirmed = st.checkbox(
        "I confirm that my recorded review "
        "accurately reflects the available evidence."
    )

    submitted = st.form_submit_button(
        "Save Review Decision"
    )

if submitted:

    if not confirmed:
        st.error("Review confirmation is required.")

    else:

        review = {
            "privacy_status": privacy,
            "privacy_issue_categories": issues,
            "privacy_reviewer_id": privacy_reviewer,
            "verified_label": label,
            "label_confidence": confidence,
            "label_reviewer_id": label_reviewer,
            "label_evidence_reference": label_evidence,
            "authenticity_status": authenticity,
            "authenticity_evidence_reference":
                authenticity_evidence,
            "usage_permission_status": permission,
            "leakage_review_status": leakage
        }

        try:

            decision, reason = evaluate_decision(
                review
            )

            # Do not permit actual acceptance until
            # evidence verification is implemented.

            if decision == "ACCEPT":

                st.warning(
                    "Acceptance is disabled until "
                    "independent evidence verification "
                    "is implemented. No decision saved."
                )

            else:

                result = save_review(
                    candidate_map[candidate_id],
                    review
                )

                st.session_state.review_notice = (
                    result["final_decision"]
                    + " - "
                    + result["decision_reason"]
                )

                st.rerun()

        except Exception:
            st.error(
                "Review could not be saved. "
                "Check the entered metadata."
            )

if "review_notice" in st.session_state:

    st.success(
        st.session_state.pop("review_notice")
    )

with st.expander("Show Provisional Source Label"):

    st.caption(
        "Source label is not independently verified."
    )

    st.write(candidate["provisional_label"])

st.sidebar.header("Review Information")

st.sidebar.write("Source: SRC001")
st.sidebar.write("Deployment: Research Prototype")
st.sidebar.write("Automatic acceptance: Disabled")
st.sidebar.write("Live URL visits: Disabled")
st.sidebar.write("Verified eligible samples: 0")

st.sidebar.warning(
    "Use one local review session at a time."
)
