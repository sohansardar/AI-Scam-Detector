from utils.analysis_consent import (
    is_analysis_authorized,
    analyze_with_consent
)

from utils.privacy_settings_manager import (
    authorize_analysis,
    withdraw_analysis_consent,
    remove_current_analysis
)


import streamlit as st
from utils.history_privacy import record_analysis

from utils.display_privacy import (
    protect_analysis_result
)

from components.explanation import render_explanation
from components.url_safety import render_url_safety
from components.risk_gauge import (
    render_risk_gauge,
    render_component_risk,
    render_priority_adjustments
)
from utils.backend import (
    INPUT_TYPES,
    MAX_INPUT_LENGTH
)


# ==========================================
# SCANNER CONFIGURATION
# ==========================================

INPUT_DETAILS = {

    "SMS": {
        "icon": "💬",
        "description": "Analyze suspicious SMS messages.",
        "placeholder": "Paste your SMS message here..."
    },

    "Email": {
        "icon": "📧",
        "description": "Analyze suspicious email content.",
        "placeholder": "Paste your email content here..."
    },

    "WhatsApp": {
        "icon": "📱",
        "description": "Analyze suspicious WhatsApp messages.",
        "placeholder": "Paste your WhatsApp message here..."
    },

    "Job Offer": {
        "icon": "💼",
        "description": "Analyze suspicious recruitment offers.",
        "placeholder": "Paste the job offer here..."
    },

    "URL": {
        "icon": "🔗",
        "description": "Analyze suspicious URL structures.",
        "placeholder": "Paste a suspicious URL here..."
    },

    "General Message": {
        "icon": "📝",
        "description": "Analyze other suspicious messages.",
        "placeholder": "Paste your message here..."
    }

}


# ==========================================
# SYNTHETIC EXAMPLE MESSAGES
# ==========================================

EXAMPLES = {

    "SMS":
        "Your bank account will be blocked. "
        "Verify your account immediately "
        "and share your OTP.",

    "Email":
        "Congratulations! You have won a cash prize. "
        "Claim your reward immediately.",

    "WhatsApp":
        "This is your bank officer. "
        "Send your OTP immediately.",

    "Job Offer":
        "You have been selected for a job. "
        "Pay Rs 1500 as a registration fee.",

    "URL":
        "http://192.0.2.10/login/verify/otp",

    "General Message":
        "Your account will be suspended. "
        "Provide your password immediately."

}


# ==========================================
# SESSION STATE
# ==========================================

def initialize_scanner():

    defaults = {

        "scanner_input_type": "SMS",

        "scanner_message": "",

        "scanner_result": None

    }

    for key, value in defaults.items():

        if key not in st.session_state:

            st.session_state[key] = value


def clear_scanner():

    st.session_state["scanner_message"] = ""

    st.session_state["scanner_result"] = None


def load_example():

    input_type = st.session_state[
        "scanner_input_type"
    ]

    st.session_state["scanner_message"] = (
        EXAMPLES[input_type]
    )

    st.session_state["scanner_result"] = None


def invalidate_result():

    st.session_state["scanner_result"] = None


# ==========================================
# DISPLAY ANALYSIS RESULT
# ==========================================


def render_sensitive_privacy_status(result):

    privacy = result.get("privacy_protection")

    if not privacy:
        st.warning(
            "Display privacy status is unavailable."
        )
        return

    st.subheader("Sensitive Information Protection")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Sensitive Items",
        privacy.get("total_detected", 0)
    )

    col2.metric(
        "Display Masking",
        "ACTIVE"
    )

    col3.metric(
        "Raw Evidence",
        "WITHHELD"
    )

    if privacy.get("sensitive_data_detected"):

        st.warning(
            "Potential sensitive information detected. "
            "Protected result display is enabled."
        )

        categories = privacy.get(
            "category_counts", {}
        )

        for category, count in categories.items():

            st.write(
                f"{category}: {count}"
            )

    else:

        st.info(
            "No sensitive patterns detected. "
            "This does not guarantee absence of private data."
        )

    st.caption(
        "Pattern-based masking is not encryption. "
        "Original input may remain in the input field "
        "until cleared. Do not enter real passwords, "
        "OTPs or confidential financial information."
    )


def render_result(result):

    render_url_safety(result)
    st.divider()


    render_sensitive_privacy_status(result)

    st.divider()


    st.divider()

    st.header("Analysis Result")

    render_risk_gauge(result)
    render_component_risk(result)
    render_priority_adjustments(result)

    # Independent URL warnings


    st.write(result["summary"])

    render_explanation(result)

    st.subheader("Safety Recommendations")

    for recommendation in result.get(
        "safety_recommendations", []
    ):

        st.write("•", recommendation)

    diagnostics = result.get(
        "backend_diagnostics", {}
    )

    if diagnostics:

        with st.expander("AI Backend Diagnostics"):

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Input Validation",
                diagnostics["input_validation"]
            )

            col2.metric(
                "Output Validation",
                diagnostics["output_validation"]
            )

            col3.metric(
                "URL Model Integrity",
                diagnostics["url_model_integrity"]
            )

            st.caption(
                "Backend Version: "
                + diagnostics["backend_version"]
            )

            st.caption(
                "Backend Processing: "
                f"{diagnostics['backend_processing_time_ms']:.2f} ms"
            )


    with st.expander("Technical Analysis"):

        st.json(result)

    st.caption(

        f"Analysis ID: {result['analysis_id']}"

    )

    st.caption(

        f"Processing time: "
        f"{result['processing_time_seconds'] * 1000:.2f} ms"

    )

    st.caption(

        "Risk scores are heuristic indicators, "
        "not verified fraud probabilities."

    )


# ==========================================
# MAIN SCANNER COMPONENT
# ==========================================


def render_analysis_consent():

    st.subheader("Analysis Privacy Permission")

    try:

        authorized = is_analysis_authorized()

    except Exception:

        st.error(
            "Privacy configuration unavailable. "
            "Analysis is blocked."
        )

        return False

    if not authorized:

        remove_current_analysis()

        st.warning(
            "Analysis consent is required before "
            "submitting messages or URLs."
        )

        st.info(
            "Submitted content is processed locally. "
            "Session history and report export "
            "require separate permissions."
        )

        st.caption(
            "Avoid submitting real passwords, OTPs "
            "or confidential financial information."
        )

        st.button(
            "Grant Analysis Consent",
            key="scanner_grant_consent",
            on_click=authorize_analysis,
            type="primary",
            width="stretch"
        )

        return False

    st.success("Analysis Consent: GRANTED")

    st.button(
        "Withdraw Analysis Consent",
        key="scanner_withdraw_consent",
        on_click=withdraw_analysis_consent,
        width="stretch"
    )

    return True


def render_scanner():

    if not render_analysis_consent():
        return

    initialize_scanner()

    st.header("🔍 Intelligent Scam Scanner")

    st.caption(

        "Analyze suspicious messages and URLs "
        "using Machine Learning and Explainable AI."

    )

    st.warning(

        "Research prototype. Low detected risk "
        "does not guarantee safety."

    )

    with st.container(border=True):

        input_type = st.radio(

            "Select Input Type",

            INPUT_TYPES,

            horizontal=True,

            key="scanner_input_type",

            format_func=lambda item: (
                f"{INPUT_DETAILS[item]['icon']} {item}"
            ),

            on_change=invalidate_result

        )

        details = INPUT_DETAILS[input_type]

        st.info(details["description"])

        left, right = st.columns(2)

        with left:

            st.button(

                "Load Example",

                on_click=load_example,

                width="stretch"

            )

        with right:

            st.button(

                "Clear Input",

                on_click=clear_scanner,

                width="stretch"

            )

        message = st.text_area(

            "Enter Message or URL",

            placeholder=details["placeholder"],

            height=220,

            max_chars=MAX_INPUT_LENGTH,

            key="scanner_message",

            on_change=invalidate_result

        )

        st.caption(

            f"{len(message):,} / "
            f"{MAX_INPUT_LENGTH:,} characters"

        )

        submitted = st.button(

            "🛡️ Analyze Risk",

            type="primary",

            width="stretch"

        )

        st.caption(

            "Local processing | "
            "No automatic website visits | "
            "No automatic blocking"

        )

    # ======================================
    # PROCESS USER INPUT
    # ======================================

    if submitted:

        st.session_state["scanner_result"] = None

        if not message.strip():

            st.warning(

                "Please enter a message or URL."

            )

        elif len(message) > MAX_INPUT_LENGTH:

            st.error(

                "Maximum input length exceeded."

            )

        else:

            try:

                with st.spinner(

                    "AI engine is analyzing your input..."

                ):

                    result = analyze_with_consent(

                        message,

                        input_type

                    )

                result = protect_analysis_result(
                    result,
                    message
                )

                st.session_state[
                    "scanner_result"
                ] = result
                try:
                    record_analysis(result)
                except Exception:
                    st.warning('Analysis completed, but history could not be updated.')

            except Exception:

                st.error(

                    "Analysis failed. "
                    "Please check the backend configuration."

                )

    # ======================================
    # SHOW CURRENT SESSION RESULT
    # ======================================

    result = st.session_state["scanner_result"]

    if result is not None:

        render_result(result)

    st.divider()

    st.caption(

        "AI Scam Detector | Version 1.0 | "
        "Research Prototype"

    )
