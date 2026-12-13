import streamlit as st

from components.text_performance import (
    render_text_performance
)

from components.url_performance import (
    render_url_performance
)

from components.risk_performance import (
    render_risk_performance
)

from components.category_performance import (
    render_category_performance
)

from utils.performance_loader import (
    check_performance_resources,
    load_risk_engine_performance
)


DASHBOARD_VERSION = "1.0"


def render_performance_header():

    st.title("Model Performance Dashboard")

    st.caption(
        "AI Scam Detector | Advanced Evaluation "
        "and Model Analytics"
    )

    st.warning(
        "Research Prototype — Evaluation results "
        "do not establish real-world fraud detection "
        "accuracy. Automatic blocking is disabled."
    )


def render_performance_summary():

    try:

        data = load_risk_engine_performance()

        metrics = data["metrics"]

    except Exception:

        st.warning(
            "Combined risk evaluation summary "
            "is unavailable."
        )

        return

    st.subheader("System Performance Summary")

    st.caption(
        "Combined Risk Engine — Synthetic Benchmark"
    )

    columns = st.columns(4)

    columns[0].metric(
        "Accuracy",
        f"{metrics['accuracy_percent']:.2f}%"
    )

    columns[1].metric(
        "Precision",
        f"{metrics['precision_percent']:.2f}%"
    )

    columns[2].metric(
        "Recall",
        f"{metrics['recall_percent']:.2f}%"
    )

    columns[3].metric(
        "F1-Score",
        f"{metrics['f1_score_percent']:.2f}%"
    )


def render_resource_status():

    with st.expander("Evaluation Resource Status"):

        try:

            status = check_performance_resources()

            columns = st.columns(3)

            columns[0].metric(
                "Risk Report Resources",
                status["status"]
            )

            columns[1].metric(
                "Available Reports",
                status["available_report_files"]
            )

            columns[2].metric(
                "Saved Graphs",
                status["available_graphs"]
            )

            if status["missing_resources"]:

                st.warning(
                    "Some required risk evaluation "
                    "resources are missing."
                )

            st.json(status)

        except Exception:

            st.warning(
                "Resource verification unavailable."
            )


def render_module_navigation():

    modules = {
        "Text AI Performance": render_text_performance,

        "URL AI Performance": render_url_performance,

        "Combined Risk Engine": render_risk_performance,

        "Category Error Analysis":
            render_category_performance
    }

    selected = st.radio(
        "Select Performance Module",
        list(modules),
        horizontal=True,
        key="performance_module_selection"
    )

    st.divider()

    try:

        modules[selected]()

    except Exception:

        st.error(
            "The selected performance module "
            "could not be rendered."
        )


def render_performance():

    render_performance_header()

    render_performance_summary()

    render_resource_status()

    st.divider()

    render_module_navigation()

    st.divider()

    st.caption(
        f"AI Scam Detector | "
        f"Performance Dashboard v{DASHBOARD_VERSION} | "
        f"Research Prototype"
    )
