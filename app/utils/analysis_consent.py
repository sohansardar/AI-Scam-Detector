from utils.consent_manager import has_consent

from utils.privacy_settings_manager import (
    verify_analysis_permission
)

from utils.privacy_manager import (
    load_privacy_config
)

from utils.backend import analyze_message


ANALYSIS_CONSENT_VERSION = "1.0"


def is_analysis_authorized():

    load_privacy_config()

    return has_consent("analysis")


def get_analysis_consent_status():

    authorized = is_analysis_authorized()

    return {
        "version": ANALYSIS_CONSENT_VERSION,
        "consent_required": True,
        "consent_granted": authorized,
        "analysis_allowed": authorized,
        "consent_scope": "current_session",
        "withdrawal_allowed": True
    }


def analyze_with_consent(
    message,
    input_type="General Message"
):

    # Permission must be checked before
    # invoking the AI backend.

    verify_analysis_permission()

    result = analyze_message(
        message,
        input_type
    )

    return result
