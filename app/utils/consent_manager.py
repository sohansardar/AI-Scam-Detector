from datetime import datetime, timezone

import streamlit as st

from utils.privacy_manager import (
    load_privacy_config
)


CONSENT_MANAGER_VERSION = "1.0"

CONSENT_STATE_KEY = "privacy_consent_state"

CONSENT_TYPES = (
    "analysis",
    "history",
    "export"
)


class ConsentRequiredError(PermissionError):

    pass


def utc_timestamp():

    return datetime.now(
        timezone.utc
    ).isoformat()


def validate_consent_type(consent_type):

    if consent_type not in CONSENT_TYPES:

        raise ValueError(
            "Unsupported consent type."
        )


def initialize_consent():

    config = load_privacy_config()

    policy_version = config[
        "privacy_policy_version"
    ]

    state = st.session_state.get(
        CONSENT_STATE_KEY
    )

    valid_state = (
        isinstance(state, dict)
        and state.get("policy_version")
        == policy_version
        and isinstance(
            state.get("permissions"), dict
        )
        and all(
            type(
                state["permissions"].get(name)
            ) is bool
            for name in CONSENT_TYPES
        )
        and isinstance(
            state.get("updated_at"), dict
        )
    )

    if not valid_state:

        st.session_state[
            CONSENT_STATE_KEY
        ] = {
            "policy_version": policy_version,

            "permissions": {
                name: False
                for name in CONSENT_TYPES
            },

            "updated_at": {
                name: None
                for name in CONSENT_TYPES
            }
        }

    return st.session_state[
        CONSENT_STATE_KEY
    ]


def set_consent(consent_type, granted):

    validate_consent_type(consent_type)

    if type(granted) is not bool:

        raise ValueError(
            "Consent must be a boolean."
        )

    state = initialize_consent()

    state["permissions"][
        consent_type
    ] = granted

    state["updated_at"][
        consent_type
    ] = utc_timestamp()

    return granted


def has_consent(consent_type):

    validate_consent_type(consent_type)

    state = initialize_consent()

    return (
        state["permissions"].get(
            consent_type
        ) is True
    )


def require_consent(consent_type):

    if not has_consent(consent_type):

        raise ConsentRequiredError(
            f"Explicit {consent_type} "
            "consent is required."
        )

    return True


def grant_consent(consent_type):

    return set_consent(
        consent_type, True
    )


def revoke_consent(consent_type):

    return set_consent(
        consent_type, False
    )


def revoke_all_consents():

    for consent_type in CONSENT_TYPES:

        revoke_consent(consent_type)

    return get_consent_status()


def consume_export_consent():

    require_consent("export")

    revoke_consent("export")

    return True


def get_consent_status():

    state = initialize_consent()

    return {
        "consent_manager_version":
            CONSENT_MANAGER_VERSION,

        "policy_version":
            state["policy_version"],

        "analysis_consent":
            has_consent("analysis"),

        "history_consent":
            has_consent("history"),

        "export_consent":
            has_consent("export"),

        "updated_at":
            dict(state["updated_at"]),

        "storage_mode":
            "session_only",

        "persistent_consent_storage":
            False
    }
