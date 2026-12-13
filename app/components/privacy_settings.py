import streamlit as st

from utils.privacy_settings_manager import (
    get_settings_status,
    authorize_analysis,
    withdraw_analysis_consent,
    update_history_permission,
    discard_export,
    remove_current_analysis,
    reset_all_privacy_settings,
    get_mandatory_safety_controls
)


def render_privacy_overview(status):

    st.subheader("Privacy Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Analysis Consent",
        "GRANTED"
        if status["analysis_consent"]
        else "DENIED"
    )

    col2.metric(
        "Session History",
        "ENABLED"
        if status["history_consent"]
        else "DISABLED"
    )

    col3.metric(
        "History Records",
        status["history_records"]
    )

    col4.metric(
        "Storage Mode",
        "SESSION ONLY"
    )

    st.caption(
        "Privacy Policy Version: "
        + status["policy_version"]
    )


def render_consent_management(status):

    st.subheader("User Consent Management")

    with st.container(border=True):

        st.markdown("#### Analysis Permission")

        st.write(
            "Authorize processing of submitted "
            "messages and URLs by the local AI system."
        )

        if status["analysis_consent"]:

            st.success("Analysis Consent: GRANTED")

            st.button(
                "Withdraw Analysis Consent",
                key="privacy_withdraw_analysis",
                on_click=withdraw_analysis_consent,
                width="stretch"
            )

        else:

            st.warning("Analysis Consent: NOT GRANTED")

            st.button(
                "Grant Analysis Consent",
                key="privacy_grant_analysis",
                on_click=authorize_analysis,
                type="primary",
                width="stretch"
            )

        st.caption(
            "Withdrawing analysis consent clears "
            "the current scanner input and result. "
            "Existing history is controlled separately."
        )

    with st.container(border=True):

        st.markdown("#### Session History Permission")

        st.write(
            "Allow temporary storage of approved "
            "analysis metadata in this session."
        )

        if status["history_consent"]:

            st.success("History Consent: GRANTED")

            st.button(
                "Disable History and Clear Records",
                key="privacy_disable_history",
                on_click=update_history_permission,
                args=(False,),
                width="stretch"
            )

        else:

            st.info("History Consent: NOT GRANTED")

            st.button(
                "Enable Session History",
                key="privacy_enable_history",
                on_click=update_history_permission,
                args=(True,),
                width="stretch"
            )

    with st.container(border=True):

        st.markdown("#### Export Authorization")

        st.write(
            "Report preparation requires separate "
            "one-time authorization from Analysis History."
        )

        if status["prepared_export_available"]:

            st.success("Prepared Report: AVAILABLE")

        else:

            st.info("Prepared Report: NOT AVAILABLE")

        st.button(
            "Revoke Export and Discard Report",
            key="privacy_discard_export",
            on_click=discard_export,
            width="stretch"
        )


def render_mandatory_protection():

    st.subheader("Mandatory Safety Protection")

    controls = get_mandatory_safety_controls()

    labels = {
        "sensitive_data_protection":
            "Sensitive Data Protection",

        "display_masking":
            "Sensitive Information Masking",

        "offline_url_analysis":
            "Offline URL Analysis",

        "independent_url_warnings":
            "Independent URL Risk Warnings",

        "metadata_only_export":
            "Metadata-only Report Export",

        "csv_formula_injection_protection":
            "CSV Formula Injection Protection",

        "automatic_blocking_disabled":
            "Automatic Blocking Disabled",

        "automatic_website_visits_disabled":
            "Automatic Website Visits Disabled",

        "research_warning_required":
            "Research Prototype Warning"
    }

    with st.container(border=True):

        for key, label in labels.items():

            col1, col2 = st.columns([3, 1])

            col1.write(label)

            if controls.get(key) is True:

                col2.success("REQUIRED")

            else:

                col2.error("CONFIG ERROR")

        st.caption(
            "These controls are mandatory and "
            "cannot be disabled through this interface. "
            "Configuration status does not establish "
            "complete runtime protection."
        )


def render_session_management(status):

    st.subheader("Session Data Management")

    col1, col2 = st.columns(2)

    col1.metric(
        "Stored Analysis Records",
        status["history_records"]
    )

    col2.metric(
        "Current Analysis",
        "AVAILABLE"
        if status["current_analysis_available"]
        else "EMPTY"
    )

    st.button(
        "Clear Current Analysis",
        key="privacy_clear_analysis",
        on_click=remove_current_analysis,
        width="stretch"
    )

    st.caption(
        "Removes current scanner input and result "
        "from application session state."
    )

    st.divider()

    st.markdown("#### Complete Privacy Reset")

    st.warning(
        "Resetting privacy clears current analysis, "
        "session history, prepared reports and "
        "all consent permissions."
    )

    with st.form(
        "privacy_reset_confirmation",
        clear_on_submit=True
    ):

        confirmed = st.checkbox(
            "I understand that session data "
            "will be removed."
        )

        submitted = st.form_submit_button(
            "Reset All Privacy Settings",
            width="stretch"
        )

    if submitted:

        if confirmed:

            reset_all_privacy_settings()

            st.rerun()

        else:

            st.warning(
                "Reset confirmation is required."
            )

    st.caption(
        "Previously downloaded files are not deleted. "
        "Session removal is not guaranteed secure erasure."
    )


def render_privacy_limitations():

    st.subheader("Privacy & Safety Limitations")

    st.info(
        "AI Scam Detector is a research prototype "
        "and is not a production fraud prevention system."
    )

    limitations = [
        "Risk scores are heuristic indicators.",
        "Low risk does not establish message or URL safety.",
        "Sensitive information detection is pattern-based.",
        "Complete sensitive data detection is not guaranteed.",
        "URL analysis does not visit or verify websites.",
        "Automatic blocking is not supported.",
        "Downloaded reports are not encrypted by the application.",
        "Session data removal is not secure memory erasure."
    ]

    for limitation in limitations:

        st.write("•", limitation)


def render_privacy_settings():

    st.header("Privacy & Safety Settings")

    st.caption(
        "Manage consent, session data and "
        "mandatory safety protections."
    )

    try:

        status = get_settings_status()

    except Exception:

        st.error(
            "Privacy configuration could not be loaded. "
            "Settings are unavailable."
        )

        return

    render_privacy_overview(status)

    st.divider()

    tabs = st.tabs([
        "Consent Management",
        "Safety Protection",
        "Session Data",
        "Limitations"
    ])

    with tabs[0]:

        render_consent_management(status)

    with tabs[1]:

        render_mandatory_protection()

    with tabs[2]:

        render_session_management(status)

    with tabs[3]:

        render_privacy_limitations()

    st.divider()

    st.caption(
        "AI Scam Detector | Privacy Policy 1.0 | "
        "Research Prototype"
    )
