import streamlit as st

from utils.privacy_manager import (
    load_privacy_config
)

from utils.consent_manager import (
    has_consent,
    grant_consent,
    revoke_consent,
    revoke_all_consents
)

from utils.history_manager import (
    add_analysis,
    get_history,
    clear_history
)


HISTORY_PRIVACY_VERSION = "1.0"


def is_history_enabled():

    load_privacy_config()

    return has_consent("history")


def enable_history():

    load_privacy_config()

    grant_consent("history")

    return True


def clear_export_permissions():

    st.session_state.pop(
        "secure_prepared_export", None
    )

    revoke_consent("export")

    st.session_state.pop(
        "history_export_consent",
        None
    )


def disable_history():

    revoke_consent("history")

    clear_history()

    clear_export_permissions()

    return True


def record_analysis(result):

    config = load_privacy_config()

    if not is_history_enabled():

        return {
            "recorded": False,
            "reason": "HISTORY_CONSENT_REQUIRED"
        }

    if not isinstance(result, dict):

        raise ValueError(
            "Invalid analysis result."
        )

    allowed_fields = (
        "analysis_id",
        "timestamp_utc",
        "input_type",
        "status",
        "risk_level",
        "base_risk_score",
        "final_risk_score",
        "processing_time_seconds"
    )

    metadata = {
        key: result[key]
        for key in allowed_fields
        if key in result
    }

    clear_export_permissions()

    add_analysis(metadata)

    limit = config["data_storage"][
        "maximum_history_records"
    ]

    history = get_history()

    if len(history) > limit:

        st.session_state[
            "analysis_history"
        ] = history[:limit]

    recorded = any(
        row.get("analysis_id")
        == metadata.get("analysis_id")
        for row in get_history()
    )

    return {
        "recorded": recorded,
        "reason": (
            "METADATA_ONLY"
            if recorded
            else "RECORD_NOT_ADDED"
        )
    }


def get_private_history():

    if not is_history_enabled():

        clear_export_permissions()

        clear_history()

        return []

    return get_history()


def clear_current_analysis():

    for key in (
        "scanner_message",
        "scanner_result"
    ):

        st.session_state.pop(
            key, None
        )

    return True


def reset_session_privacy():

    revoke_all_consents()

    clear_history()

    clear_current_analysis()

    clear_export_permissions()

    return True


def get_history_privacy_status():

    config = load_privacy_config()

    enabled = is_history_enabled()

    history = get_private_history()

    return {
        "history_privacy_version":
            HISTORY_PRIVACY_VERSION,

        "history_enabled": enabled,

        "history_records": len(history),

        "maximum_history_records":
            config["data_storage"][
                "maximum_history_records"
            ],

        "storage_mode": "session_only",

        "metadata_only": True,

        "original_message_storage": False,

        "raw_url_storage": False,

        "automatic_disk_storage": False,

        "production_ready": False
    }
