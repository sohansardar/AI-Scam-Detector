
import streamlit as st
import plotly.graph_objects as go

from utils.backend import (
    check_backend,
    load_performance_report
)


def render_dashboard():

    st.header("System Overview")

    st.caption(
        "AI Scam Detector | System Dashboard"
    )

    health = check_backend()

    if health["files_available"]:

        st.success("Required AI backend files available")

    else:

        st.error("Backend files missing")

        st.write(health["missing_files"])

    try:

        report = load_performance_report()

    except Exception:

        st.error("Evaluation report unavailable.")

        return

    metrics = report["system_performance"]

    matrix = report["confusion_matrix"]

    testing = report["automated_testing"]

    quality = report["dataset_quality"]

    errors = report["error_analysis"]

    # =====================================
    # PERFORMANCE METRIC CARDS
    # =====================================

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Benchmark Accuracy",
        f"{metrics['accuracy_percent']:.2f}%"
    )

    col2.metric(
        "Precision",
        f"{metrics['precision_percent']:.2f}%"
    )

    col3.metric(
        "Recall",
        f"{metrics['recall_percent']:.2f}%"
    )

    col4.metric(
        "F1-score",
        f"{metrics['f1_score_percent']:.2f}%"
    )

    st.caption(
        "Results from a 100-sample synthetic benchmark. "
        "Real-world accuracy is not established."
    )

    st.divider()

    # =====================================
    # SYSTEM STATISTICS
    # =====================================

    st.subheader("System Statistics")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Test Samples",
        quality["total_samples"]
    )

    col2.metric(
        "Automated Tests",
        f"{testing['passed']}/{testing['total_tests']}"
    )

    col3.metric(
        "Quality Checks",
        f"{quality['checks_passed']}/"
        f"{quality['quality_checks']}"
    )

    col4.metric(
        "Average Processing",
        f"{metrics['average_processing_time_ms']:.2f} ms"
    )

    st.divider()

    # =====================================
    # INTERACTIVE PERFORMANCE CHARTS
    # =====================================

    st.subheader("Benchmark Performance")

    left, right = st.columns(2)

    with left:

        fig = go.Figure(

            data=[go.Pie(

                labels=[
                    "Correct Predictions",
                    "Incorrect Predictions"
                ],

                values=[
                    metrics["correct_predictions"],
                    metrics["incorrect_predictions"]
                ],

                hole=0.72,

                marker=dict(
                    colors=[
                        "#22C55E",
                        "#EF4444"
                    ]
                ),

                textinfo="percent"

            )]

        )

        fig.add_annotation(

            text=f"{metrics['accuracy_percent']:.0f}%",

            x=0.5,

            y=0.5,

            showarrow=False,

            font=dict(
                size=32,
                color="#38BDF8"
            )

        )

        fig.update_layout(

            title="Prediction Performance",

            template="plotly_dark",

            paper_bgcolor="rgba(0,0,0,0)",

            plot_bgcolor="rgba(0,0,0,0)",

            height=350,

            legend=dict(
                orientation="h",
                y=-0.15
            ),

            margin=dict(
                l=15,
                r=15,
                t=60,
                b=40
            )

        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

    with right:

        fig = go.Figure(

            data=[go.Bar(

                x=[
                    "True Negative",
                    "True Positive",
                    "False Positive",
                    "False Negative"
                ],

                y=[
                    matrix["true_negatives"],
                    matrix["true_positives"],
                    matrix["false_positives"],
                    matrix["false_negatives"]
                ],

                marker_color=[
                    "#22C55E",
                    "#38BDF8",
                    "#F59E0B",
                    "#EF4444"
                ],

                text=[
                    matrix["true_negatives"],
                    matrix["true_positives"],
                    matrix["false_positives"],
                    matrix["false_negatives"]
                ],

                textposition="outside"

            )]

        )

        fig.update_layout(

            title="Classification Outcomes",

            template="plotly_dark",

            paper_bgcolor="rgba(0,0,0,0)",

            plot_bgcolor="rgba(0,0,0,0)",

            height=350,

            yaxis_title="Number of Samples",

            margin=dict(
                l=15,
                r=15,
                t=60,
                b=40
            )

        )

        fig.update_yaxes(
            range=[0, 55]
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

    st.divider()

    # =====================================
    # AI MODULE INFORMATION
    # =====================================

    st.subheader("AI Detection Modules")

    col1, col2 = st.columns(2)

    with col1:

        with st.container(border=True):

            st.markdown("### Text Analysis")

            st.write("Algorithm: Linear SVM")

            st.write("Feature Extraction: TF-IDF")

            st.caption(
                "SMS spam classification model"
            )

        with st.container(border=True):

            st.markdown("### Rule Engine")

            st.write("Pattern-Based Detection")

            st.write("Credential and OTP Indicators")

            st.caption(
                "Heuristic suspicious-pattern analysis"
            )

    with col2:

        with st.container(border=True):

            st.markdown("### URL Analysis")

            st.write("Algorithm: Random Forest V2")

            st.write("Numerical Features: 25")

            st.caption(
                "URL structure analysis"
            )

        with st.container(border=True):

            st.markdown("### Explainable AI")

            st.write("Component Risk Contributions")

            st.write("Safety Recommendations")

            st.caption(
                "Transparent risk explanations"
            )

    st.divider()

    # =====================================
    # SYSTEM LIMITATIONS
    # =====================================

    st.subheader("System Limitations")

    col1, col2 = st.columns(2)

    col1.metric(

        "False Positive Rate",

        f"{errors['false_positive_rate_percent']:.2f}%"

    )

    col2.metric(

        "False Negative Rate",

        f"{errors['false_negative_rate_percent']:.2f}%"

    )

    st.warning(

        "The system missed 26% of scam scenarios "
        "in its synthetic benchmark. "
        "Always independently verify suspicious requests."

    )

    st.info(

        "Deployment Mode: Research Prototype. "
        "Automatic blocking is disabled. "
        "Risk scores are not calibrated fraud probabilities."

    )
