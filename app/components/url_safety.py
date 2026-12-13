import streamlit as st

from utils.url_safety_manager import (
    build_url_safety_report
)


def render_url_safety(result):

    report = build_url_safety_report(result)

    if report["status"] == "NO_URL_EVIDENCE":
        return

    st.subheader("Independent URL Risk Assessment")

    st.caption(
        "URL-specific scores are separate from the "
        "final combined risk score."
    )

    score = report["maximum_url_risk_score"]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Maximum URL-Specific Risk Score",
        f"{score:.2f}/100"
        if score is not None
        else "Unavailable"
    )

    col2.metric(
        "Elevated Warnings",
        report["warning_count"]
    )

    col3.metric(
        "Analysis Mode",
        "OFFLINE"
    )

    if report["independent_warning"]:

        st.error(
            "Elevated URL risk detected. "
            "Do not open suspicious links or "
            "provide sensitive information."
        )

        if report["lower_combined_risk"]:

            st.warning(
                "The combined risk score is lower "
                "than the URL warning threshold. "
                "Do not ignore the independent "
                "URL warning."
            )

        for item in report["warnings"]:

            label = item["url_reference"]

            risk = item["risk_score"]

            level = item["risk_level"]

            st.warning(
                f"{label}: {level} "
                f"({risk:.2f}/100)"
            )

        st.markdown("**Recommended precautions**")

        st.write(
            "• Verify the sender independently."
        )

        st.write(
            "• Access official services through "
            "a trusted application or bookmark."
        )

        st.write(
            "• Never provide passwords, OTPs "
            "or payment details through "
            "unverified links."
        )

    elif report["status"] == (
        "URL_ASSESSMENT_INCOMPLETE"
    ):

        st.warning(
            "One or more URL assessments are "
            "unavailable. Safety cannot be verified."
        )

    else:

        st.info(
            "No elevated URL warning was generated. "
            "This does not establish website safety."
        )

    with st.expander("URL Safety Details"):

        if report["url_records"]:

            st.dataframe(
                report["url_records"],
                hide_index=True,
                width="stretch"
            )

        st.write(
            "Independent warning threshold:",
            report["warning_threshold"]
        )

        st.write("Website visited: No")
        st.write("Automatic URL opening: Disabled")
        st.write("Automatic blocking: Disabled")
        st.write("Website safety verified: No")

    st.caption(report["disclaimer"])

    st.caption(
        "URL identifiers are anonymized "
        "for privacy protection."
    )
