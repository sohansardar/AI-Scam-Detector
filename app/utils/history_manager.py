import streamlit as st

from collections import Counter
from copy import deepcopy


HISTORY_KEY = "analysis_history"
MAX_HISTORY_RECORDS = 100

HISTORY_FIELDS = (
    "analysis_id",
    "timestamp_utc",
    "input_type",
    "status",
    "risk_level",
    "base_risk_score",
    "final_risk_score",
    "processing_time_seconds"
)


def initialize_history():

    if HISTORY_KEY not in st.session_state:
        st.session_state[HISTORY_KEY] = []


def add_analysis(result):

    initialize_history()

    if not isinstance(result, dict):
        raise ValueError("Invalid analysis result.")

    analysis_id = result.get("analysis_id")

    if not analysis_id:
        raise ValueError("Analysis ID is missing.")

    history = st.session_state[HISTORY_KEY]

    if any(
        item["analysis_id"] == analysis_id
        for item in history
    ):
        return False

    record = {
        field: result.get(field)
        for field in HISTORY_FIELDS
    }

    record["deployment_mode"] = "research_prototype"
    record["calibrated_probability"] = False
    record["safety_verified"] = False

    history.insert(0, deepcopy(record))

    st.session_state[HISTORY_KEY] = (
        history[:MAX_HISTORY_RECORDS]
    )

    return True


def get_history():

    initialize_history()

    return deepcopy(
        st.session_state[HISTORY_KEY]
    )


def get_filtered_history(
    risk_level="All",
    input_type="All"
):

    history = get_history()

    if risk_level != "All":

        history = [
            item for item in history
            if item.get("risk_level") == risk_level
        ]

    if input_type != "All":

        history = [
            item for item in history
            if item.get("input_type") == input_type
        ]

    return history


def get_history_statistics():

    history = get_history()

    risk_counts = Counter(
        item.get("risk_level", "UNKNOWN")
        for item in history
    )

    input_counts = Counter(
        item.get("input_type", "Unknown")
        for item in history
    )

    scores = [
        item["final_risk_score"]
        for item in history
        if item.get("final_risk_score") is not None
    ]

    average_score = (
        round(sum(scores) / len(scores), 2)
        if scores else None
    )

    return {
        "total_analyses": len(history),

        "low_risk": risk_counts.get(
            "LOW DETECTED RISK", 0
        ),

        "suspicious": risk_counts.get(
            "SUSPICIOUS", 0
        ),

        "high_risk": risk_counts.get(
            "HIGH RISK", 0
        ),

        "critical_risk": risk_counts.get(
            "CRITICAL RISK", 0
        ),

        "insufficient_evidence": risk_counts.get(
            "INSUFFICIENT EVIDENCE", 0
        ),

        "average_risk_score": average_score,

        "risk_distribution": dict(risk_counts),

        "input_distribution": dict(input_counts),

        "storage_mode": "session_only",

        "maximum_records": MAX_HISTORY_RECORDS
    }


def delete_analysis(analysis_id):

    initialize_history()

    history = st.session_state[HISTORY_KEY]

    updated_history = [
        item for item in history
        if item.get("analysis_id") != analysis_id
    ]

    st.session_state[HISTORY_KEY] = updated_history

    return len(updated_history) < len(history)


def clear_history():

    initialize_history()

    st.session_state[HISTORY_KEY] = []


def get_privacy_status():

    return {
        "storage_mode": "session_only",
        "automatic_disk_storage": False,
        "original_message_stored_in_history": False,
        "raw_url_stored_in_history": False,
        "matched_evidence_stored_in_history": False,
        "maximum_records": MAX_HISTORY_RECORDS,
        "user_can_clear_history": True
    }
