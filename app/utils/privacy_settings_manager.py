import streamlit as st

from utils.privacy_manager import (
    load_privacy_config
)

from utils.consent_manager import (
    has_consent,
    grant_consent,
    revoke_consent,
    require_consent
)

from utils.history_privacy import (
    enable_history,
    disable_history,
    get_private_history,
    clear_current_analysis,
    clear_export_permissions,
    reset_session_privacy
)


PRIVACY_SETTINGS_VERSION = "1.0"

EXPORT_STATE_KEY = "secure_prepared_export"


def get_settings_status():

    config = load_privacy_config()

    history_enabled = has_consent("history")

    records = get_private_history()

    return {
        "settings_version":
            PRIVACY_SETTINGS_VERSION,

        "policy_version":
            config["privacy_policy_version"],

        "analysis_consent":
            has_consent("analysis"),

        "history_consent":
            history_enabled,

        "export_consent":
            has_consent("export"),

        "prepared_export_available":
            history_enabled and bool(
                st.session_state.get(
                    EXPORT_STATE_KEY
                )
            ),

        "history_records":
            len(records),

        "current_analysis_available":
            st.session_state.get(
                "scanner_result"
            ) is not None,

        "sensitive_data_protection":
            config["sensitive_data"][
                "protection_enabled"
            ],

        "display_masking":
            config["sensitive_data"][
                "mask_sensitive_display"
            ],

        "offline_url_analysis":
            config["url_safety"][
                "offline_analysis_only"
            ],

        "metadata_only_export":
            config["report_export"][
                "metadata_only"
            ],

        "storage_mode":
            config["data_storage"][
                "storage_mode"
            ],

        "automatic_blocking":
            False,

        "production_ready":
            False
    }


def authorize_analysis():

    load_privacy_config()

    grant_consent("analysis")

    return True


def withdraw_analysis_consent():

    revoke_consent("analysis")

    clear_current_analysis()

    return True


def verify_analysis_permission():

    load_privacy_config()

    require_consent("analysis")

    return True


def update_history_permission(enabled):

    if not isinstance(enabled, bool):

        raise TypeError(
            "Permission must be boolean."
        )

    if enabled:

        enable_history()

    else:

        disable_history()

        st.session_state.pop(
            EXPORT_STATE_KEY, None
        )

    return enabled


def discard_export():

    clear_export_permissions()

    st.session_state.pop(
        EXPORT_STATE_KEY, None
    )

    return True


def remove_current_analysis():

    clear_current_analysis()

    return True


def reset_all_privacy_settings():

    reset_session_privacy()

    st.session_state.pop(
        EXPORT_STATE_KEY, None
    )

    return True


def get_mandatory_safety_controls():

    config = load_privacy_config()

    return {
        "sensitive_data_protection":
            config["sensitive_data"][
                "protection_enabled"
            ],

        "display_masking":
            config["sensitive_data"][
                "mask_sensitive_display"
            ],

        "offline_url_analysis":
            config["url_safety"][
                "offline_analysis_only"
            ],

        "independent_url_warnings":
            config["url_safety"][
                "show_independent_url_warning"
            ],

        "metadata_only_export":
            config["report_export"][
                "metadata_only"
            ],

        "csv_formula_injection_protection":
            config["report_export"][
                "prevent_csv_formula_injection"
            ],

        "automatic_blocking_disabled":
            not config["safety"][
                "allow_automatic_blocking"
            ],

        "automatic_website_visits_disabled":
            not config["url_safety"][
                "allow_website_visits"
            ],

        "research_warning_required":
            config["safety"][
                "require_research_warning"
            ]
    }
