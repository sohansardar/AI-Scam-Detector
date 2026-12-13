import hashlib
import json
import streamlit as st

from utils.consent_manager import (
    grant_consent,
    revoke_consent
)

from utils.history_privacy import (
    is_history_enabled
)

from utils.secure_export import (
    prepare_secure_records,
    generate_secure_export
)


EXPORT_STATE_KEY = "secure_prepared_export"


def clear_prepared_export():

    st.session_state.pop(
        EXPORT_STATE_KEY, None
    )

    revoke_consent("export")


def records_fingerprint(records):

    protected = prepare_secure_records(
        records
    )

    content = json.dumps(
        protected,
        sort_keys=True,
        allow_nan=False
    )

    return hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()


def render_export_controls(records):

    st.subheader("Secure Report Export")

    if not is_history_enabled():

        clear_prepared_export()

        st.info(
            "Enable history before exporting reports."
        )

        return

    if not records:

        clear_prepared_export()

        st.info(
            "No analysis records available."
        )

        return

    try:

        fingerprint = records_fingerprint(
            records
        )

    except Exception:

        clear_prepared_export()

        st.error(
            "Report metadata validation failed."
        )

        return

    st.info(
        "Reports contain approved analysis metadata "
        "only. Original messages, raw URLs and "
        "matched evidence are excluded."
    )

    st.caption(
        "Research prototype. Risk scores are "
        "not verified fraud probabilities."
    )

    col1, col2 = st.columns(2)

    col1.metric(
        "Available Records",
        len(records)
    )

    col2.metric(
        "Export Protection",
        "ACTIVE"
    )

    with st.form(
        "secure_export_authorization",
        clear_on_submit=True
    ):

        file_format = st.radio(
            "Select Report Format",
            ["PDF", "CSV", "JSON"],
            horizontal=True
        )

        consent = st.checkbox(
            "I authorize preparation of this "
            "metadata-only report."
        )

        submitted = st.form_submit_button(
            "Prepare Secure Report",
            type="primary",
            width="stretch"
        )

    if submitted:

        clear_prepared_export()

        if not consent:

            st.warning(
                "Explicit export consent is required."
            )

        else:

            try:

                grant_consent("export")

                report = generate_secure_export(
                    records,
                    file_format
                )

                report["fingerprint"] = fingerprint

                st.session_state[
                    EXPORT_STATE_KEY
                ] = report

            except Exception:

                clear_prepared_export()

                st.error(
                    "Secure report generation failed."
                )

            finally:

                revoke_consent("export")

    prepared = st.session_state.get(
        EXPORT_STATE_KEY
    )

    if prepared:

        if prepared.get(
            "fingerprint"
        ) != fingerprint:

            clear_prepared_export()

            st.warning(
                "History selection changed. "
                "Prepare a new report."
            )

            return

        st.success(
            "Secure report prepared successfully."
        )

        st.write(
            "Format:", prepared["format"]
        )

        st.write(
            "Records:", prepared["record_count"]
        )

        st.download_button(
            label=(
                "Download "
                + prepared["format"]
                + " Report"
            ),
            data=prepared["content"],
            file_name=prepared["filename"],
            mime=prepared["mime_type"],
            on_click="ignore",
            width="stretch"
        )

        st.button(
            "Discard Prepared Report",
            on_click=clear_prepared_export,
            width="stretch"
        )

        st.caption(
            "Preparation authorization has been "
            "consumed. The prepared report remains "
            "available until discarded or invalidated."
        )

    st.caption(
        "Downloaded files remain on your device. "
        "Clearing application history does not "
        "delete previously downloaded files."
    )
