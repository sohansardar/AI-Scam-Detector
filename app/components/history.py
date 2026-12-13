from components.export_controls import (
    render_export_controls,
    clear_prepared_export
)

import streamlit as st
import plotly.graph_objects as go

from utils.history_manager import (
    initialize_history,
    get_history,
    get_filtered_history,
    get_history_statistics,
    delete_analysis,
    clear_history,
    get_privacy_status
)



RISK_LEVELS = [
    "All",
    "LOW DETECTED RISK",
    "SUSPICIOUS",
    "HIGH RISK",
    "CRITICAL RISK",
    "INSUFFICIENT EVIDENCE"
]

INPUT_TYPES = [
    "All",
    "SMS",
    "Email",
    "WhatsApp",
    "Job Offer",
    "URL",
    "General Message"
]

RISK_COLORS = {
    "LOW DETECTED RISK": "#22C55E",
    "SUSPICIOUS": "#F59E0B",
    "HIGH RISK": "#F97316",
    "CRITICAL RISK": "#EF4444",
    "INSUFFICIENT EVIDENCE": "#94A3B8"
}


def render_history_metrics(stats):

    st.subheader("Session Statistics")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Analyses",
        stats["total_analyses"]
    )

    col2.metric(
        "Critical Risk",
        stats["critical_risk"]
    )

    col3.metric(
        "High Risk",
        stats["high_risk"]
    )

    average = stats["average_risk_score"]

    col4.metric(
        "Average Risk Score",
        f"{average:.2f}/100"
        if average is not None
        else "Unavailable"
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Low Detected Risk",
        stats["low_risk"]
    )

    col2.metric(
        "Suspicious",
        stats["suspicious"]
    )

    col3.metric(
        "Insufficient Evidence",
        stats["insufficient_evidence"]
    )

    st.caption(
        "Statistics describe this session only. "
        "Average risk excludes unavailable scores."
    )


def render_history_charts(stats):

    st.subheader("Analysis Distribution")

    left, right = st.columns(2)

    risk_data = stats["risk_distribution"]
    input_data = stats["input_distribution"]

    with left:

        fig = go.Figure(go.Pie(
            labels=list(risk_data.keys()),
            values=list(risk_data.values()),
            hole=0.65,
            marker=dict(
                colors=[
                    RISK_COLORS.get(
                        label, "#94A3B8"
                    )
                    for label in risk_data
                ]
            )
        ))

        fig.update_layout(
            title="Risk Classification Distribution",
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            height=350,
            legend=dict(orientation="h"),
            margin=dict(l=15, r=15, t=60, b=40)
        )

        st.plotly_chart(fig, width="stretch")

    with right:

        fig = go.Figure(go.Bar(
            x=list(input_data.keys()),
            y=list(input_data.values()),
            marker_color="#38BDF8",
            text=list(input_data.values()),
            textposition="auto"
        ))

        fig.update_layout(
            title="Input Type Distribution",
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=350,
            yaxis_title="Number of Analyses",
            yaxis=dict(dtick=1),
            margin=dict(l=20, r=20, t=60, b=40)
        )

        st.plotly_chart(fig, width="stretch")


def render_history_table(records):

    st.subheader("Analysis Records")

    if not records:

        st.info("No matching analysis records.")
        return

    rows = []

    for item in records:

        processing = item.get(
            "processing_time_seconds"
        )

        rows.append({
            "Analysis ID": item.get("analysis_id"),
            "Timestamp (UTC)": item.get("timestamp_utc"),
            "Input Type": item.get("input_type"),
            "Risk Score": item.get("final_risk_score"),
            "Risk Classification": item.get("risk_level"),
            "Processing (ms)": (
                round(processing * 1000, 2)
                if processing is not None
                else None
            )
        })

    st.dataframe(
        rows,
        hide_index=True,
        width="stretch"
    )




def render_history_management(records):

    st.subheader("Manage History")

    if not records:
        return

    with st.expander("Delete Individual Analysis"):

        ids = [
            item["analysis_id"]
            for item in records
        ]

        selected = st.selectbox(
            "Select Analysis ID",
            options=ids,
            key="history_delete_id"
        )

        confirm_delete = st.checkbox(
            "Confirm deletion of selected record.",
            key="history_confirm_delete"
        )

        if st.button(
            "Delete Selected Record",
            disabled=not confirm_delete,
            key="history_delete_button"
        ):

            clear_prepared_export()
            delete_analysis(selected)
            st.rerun()

    with st.expander("Clear All History"):

        st.warning(
            "This removes all analysis records "
            "from the current session."
        )

        confirm_clear = st.checkbox(
            "I understand that this cannot be undone.",
            key="history_confirm_clear"
        )

        if st.button(
            "Clear All History",
            disabled=not confirm_clear,
            key="history_clear_button"
        ):

            clear_prepared_export()
            clear_history()
            st.rerun()


def render_privacy_information():

    with st.expander("History Privacy Information"):

        st.write(
            "History is stored temporarily in "
            "the current application session."
        )

        st.write(
            "Original messages, raw URLs and matched "
            "evidence are not included in history."
        )

        st.write(
            "No automatic disk storage is performed "
            "by the history manager."
        )

        st.write(
            "Clearing history does not delete downloaded "
            "reports or the current scanner input."
        )

        st.json(get_privacy_status())



from utils.history_privacy import (
    is_history_enabled,
    enable_history,
    disable_history,
    get_private_history
)


def render_history_privacy_controls():

    st.subheader("Session History Privacy")

    st.caption(
        "History is disabled by default. "
        "Only analysis metadata is retained "
        "when you explicitly enable it."
    )

    enabled = is_history_enabled()

    if enabled:

        st.success("Session History: ENABLED")

        st.button(
            "Disable History and Clear Records",
            key="disable_private_history",
            on_click=disable_history
        )

    else:

        get_private_history()

        st.info("Session History: DISABLED")

        st.button(
            "Enable Session History",
            key="enable_private_history",
            on_click=enable_history
        )

    st.caption(
        "Disabling history clears session records. "
        "Previously downloaded reports are not deleted."
    )

    return enabled


def render_history():

    if not render_history_privacy_controls():
        clear_prepared_export()
        return

    st.divider()


    initialize_history()

    st.header("Analysis History")

    st.caption(
        "Review, filter and export previous "
        "analysis summaries."
    )

    st.info(
        "Session-only storage | Maximum 100 records | "
        "Original messages excluded"
    )

    history = get_private_history()

    stats = get_history_statistics()

    render_history_metrics(stats)

    if not history:
        clear_prepared_export()

        st.info(
            "No analysis history yet. "
            "Run an analysis from Scam Scanner."
        )

        render_privacy_information()
        return

    st.divider()

    render_history_charts(stats)

    st.divider()

    st.subheader("Filter Analysis History")

    col1, col2 = st.columns(2)

    risk_level = col1.selectbox(
        "Risk Classification",
        options=RISK_LEVELS,
        key="history_risk_filter"
    )

    input_type = col2.selectbox(
        "Input Type",
        options=INPUT_TYPES,
        key="history_input_filter"
    )

    filtered = get_filtered_history(
        risk_level=risk_level,
        input_type=input_type
    )

    st.caption(
        f"Showing {len(filtered)} "
        f"of {len(history)} records."
    )

    render_history_table(filtered)

    st.divider()

    render_export_controls(filtered)

    st.divider()

    render_history_management(history)

    render_privacy_information()

    st.caption(
        "AI Scam Detector | Research Prototype | "
        "Risk scores are heuristic indicators."
    )
