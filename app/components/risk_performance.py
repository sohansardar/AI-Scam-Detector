import math

import streamlit as st
import plotly.graph_objects as go

from utils.performance_loader import (
    load_risk_engine_performance,
    discover_evaluation_graphs
)


def load_combined_performance():

    data = load_risk_engine_performance()

    metrics = data["metrics"]
    matrix = data["confusion_matrix"]
    errors = data["error_analysis"]

    tn = matrix["true_negatives"]
    fp = matrix["false_positives"]
    fn = matrix["false_negatives"]
    tp = matrix["true_positives"]

    total = tn + fp + fn + tp

    fpr = fp / (tn + fp) * 100
    fnr = fn / (tp + fn) * 100

    if abs(
        fpr - errors["false_positive_rate_percent"]
    ) > 0.02:
        raise ValueError(
            "False positive rate mismatch."
        )

    if abs(
        fnr - errors["false_negative_rate_percent"]
    ) > 0.02:
        raise ValueError(
            "False negative rate mismatch."
        )

    if errors["total_errors"] != fp + fn:
        raise ValueError("Error count mismatch.")

    if data["dataset_type"] != "synthetic_benchmark":
        raise ValueError("Unexpected dataset type.")

    for key in (
        "average_processing_time_ms",
        "total_evaluation_time_seconds"
    ):

        value = float(metrics[key])

        if not math.isfinite(value) or value < 0:
            raise ValueError(
                f"Invalid processing metric: {key}"
            )

    coverage = float(
        metrics["classification_coverage_percent"]
    )

    if not math.isfinite(coverage) or not 0 <= coverage <= 100:
        raise ValueError("Invalid coverage.")

    if abs(coverage - 100) > 0.02:
        raise ValueError(
            "Coverage inconsistent with classified counts."
        )

    tests = data["automated_testing"]

    if not 0 <= tests["passed"] <= tests["total_tests"]:
        raise ValueError("Invalid test counts.")

    quality = data["dataset_quality"]

    if not 0 <= quality["checks_passed"] <= quality["quality_checks"]:
        raise ValueError("Invalid quality check counts.")

    data["derived_metrics"] = {
        "total_samples": total,
        "false_positive_rate": fpr,
        "false_negative_rate": fnr,
        "balanced_accuracy": (
            tp / (tp + fn)
            + tn / (tn + fp)
        ) / 2 * 100
    }

    data["graphs"] = discover_evaluation_graphs()

    data["validation_status"] = "PASSED"

    return data


def style_chart(fig, height=380):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=height,
        margin=dict(l=30, r=20, t=60, b=40)
    )

    return fig


def render_overview(data):

    st.subheader("Combined Risk Engine Overview")

    st.warning(
        "Synthetic benchmark results. "
        "Real-world fraud detection accuracy "
        "has not been established."
    )

    metrics = data["metrics"]

    fields = [
        ("Accuracy", "accuracy_percent"),
        ("Precision", "precision_percent"),
        ("Recall", "recall_percent"),
        ("F1-Score", "f1_score_percent"),
        ("Specificity", "specificity_percent"),
        (
            "Classification Coverage",
            "classification_coverage_percent"
        )
    ]

    for start in (0, 3):

        columns = st.columns(3)

        for column, (label, key) in zip(
            columns,
            fields[start:start + 3]
        ):

            column.metric(
                label,
                f"{metrics[key]:.2f}%"
            )

    left, right = st.columns(2)

    with left:

        fig = go.Figure(go.Pie(
            labels=["Correct", "Incorrect"],
            values=[
                metrics["correct_predictions"],
                metrics["incorrect_predictions"]
            ],
            hole=0.70,
            marker=dict(
                colors=["#22C55E", "#EF4444"]
            )
        ))

        fig.add_annotation(
            text=f"{metrics['accuracy_percent']:.2f}%",
            x=0.5,
            y=0.5,
            showarrow=False,
            font=dict(size=26)
        )

        fig.update_layout(
            title="Prediction Outcomes"
        )

        st.plotly_chart(
            style_chart(fig),
            width="stretch"
        )

    with right:

        fig = go.Figure(go.Bar(
            x=[
                label
                for label, key in fields[:5]
            ],
            y=[
                metrics[key]
                for label, key in fields[:5]
            ],
            marker_color=[
                "#38BDF8",
                "#818CF8",
                "#F59E0B",
                "#22C55E",
                "#14B8A6"
            ],
            text=[
                f"{metrics[key]:.2f}%"
                for label, key in fields[:5]
            ],
            textposition="outside"
        ))

        fig.update_layout(
            title="Classification Metrics",
            yaxis=dict(
                range=[0, 110],
                title="Performance (%)"
            )
        )

        st.plotly_chart(
            style_chart(fig),
            width="stretch"
        )

    columns = st.columns(3)

    columns[0].metric(
        "Total Samples",
        data["derived_metrics"]["total_samples"]
    )

    columns[1].metric(
        "Correct Predictions",
        metrics["correct_predictions"]
    )

    columns[2].metric(
        "Incorrect Predictions",
        metrics["incorrect_predictions"]
    )


def render_confusion_matrix(data):

    st.subheader("Risk Classification Confusion Matrix")

    matrix = data["confusion_matrix"]

    tn = matrix["true_negatives"]
    fp = matrix["false_positives"]
    fn = matrix["false_negatives"]
    tp = matrix["true_positives"]

    labels = ["Legitimate", "Scam"]

    fig = go.Figure(go.Heatmap(
        z=[[tn, fp], [fn, tp]],
        x=labels,
        y=labels,
        text=[
            [f"TN: {tn}", f"FP: {fp}"],
            [f"FN: {fn}", f"TP: {tp}"]
        ],
        texttemplate="%{text}",
        textfont=dict(size=22),
        colorscale="Blues",
        showscale=False,
        hovertemplate=(
            "Actual: %{y}<br>"
            "Predicted: %{x}<br>"
            "Count: %{z}<extra></extra>"
        )
    ))

    fig.update_layout(
        title="Combined Risk Engine",
        xaxis_title="Predicted Classification",
        yaxis_title="Actual Classification"
    )

    fig.update_yaxes(autorange="reversed")

    st.plotly_chart(
        style_chart(fig, 420),
        width="stretch"
    )

    columns = st.columns(4)

    columns[0].metric("True Negative", tn)
    columns[1].metric("False Positive", fp)
    columns[2].metric("False Negative", fn)
    columns[3].metric("True Positive", tp)

    derived = data["derived_metrics"]

    columns = st.columns(3)

    columns[0].metric(
        "False Positive Rate",
        f"{derived['false_positive_rate']:.2f}%"
    )

    columns[1].metric(
        "False Negative Rate",
        f"{derived['false_negative_rate']:.2f}%"
    )

    columns[2].metric(
        "Balanced Accuracy",
        f"{derived['balanced_accuracy']:.2f}%"
    )

    st.warning(
        f"{fn} scam samples were missed and "
        f"{fp} legitimate samples were incorrectly "
        "flagged in this synthetic benchmark."
    )


def render_processing_performance(data):

    st.subheader("Processing Performance")

    metrics = data["metrics"]

    columns = st.columns(3)

    columns[0].metric(
        "Average Processing Time",
        f"{metrics['average_processing_time_ms']:.2f} ms"
    )

    columns[1].metric(
        "Total Evaluation Time",
        f"{metrics['total_evaluation_time_seconds']:.4f} s"
    )

    columns[2].metric(
        "Classification Coverage",
        f"{metrics['classification_coverage_percent']:.2f}%"
    )

    st.caption(
        "Recorded benchmark execution times. "
        "These are not live application latency "
        "or guaranteed production response times."
    )

    st.subheader("Automated Testing")

    tests = data["automated_testing"]

    columns = st.columns(3)

    columns[0].metric(
        "Total Tests",
        tests["total_tests"]
    )

    columns[1].metric(
        "Passed Tests",
        tests["passed"]
    )

    columns[2].metric(
        "Pass Rate",
        f"{tests['pass_rate_percent']:.2f}%"
    )

    st.progress(
        tests["passed"] / tests["total_tests"]
        if tests["total_tests"] else 0.0
    )

    st.caption(
        "Recorded Phase 10 functional regression "
        "tests, not the current web application "
        "test suite."
    )

    st.subheader("Dataset Quality Verification")

    quality = data["dataset_quality"]

    columns = st.columns(3)

    columns[0].metric(
        "Quality Checks",
        quality["quality_checks"]
    )

    columns[1].metric(
        "Checks Passed",
        quality["checks_passed"]
    )

    columns[2].metric(
        "Exact Training Overlap",
        quality["exact_training_overlap"]
    )

    with st.expander("Dataset Quality Report"):
        st.json(quality)


def render_dataset_details(data):

    st.subheader("Evaluation Dataset")

    quality = data["dataset_quality"]

    columns = st.columns(3)

    columns[0].metric(
        "Total Samples",
        quality["total_samples"]
    )

    columns[1].metric(
        "Legitimate Samples",
        quality["legitimate_samples"]
    )

    columns[2].metric(
        "Scam Samples",
        quality["scam_samples"]
    )

    fig = go.Figure(go.Pie(
        labels=["Legitimate", "Scam"],
        values=[
            quality["legitimate_samples"],
            quality["scam_samples"]
        ],
        hole=0.60,
        marker=dict(
            colors=["#38BDF8", "#F97316"]
        )
    ))

    fig.update_layout(
        title="Synthetic Dataset Distribution"
    )

    st.plotly_chart(
        style_chart(fig, 340),
        width="stretch"
    )

    st.subheader("Evaluation Configuration")

    st.write(
        "Dataset Type:",
        data["dataset_type"]
    )

    st.write(
        "Classification Threshold:",
        data["classification_threshold"]
    )

    st.write(
        "Elevated URL Warning Override:",
        data["elevated_url_warning_override"]
    )

    st.write(
        "Recorded Dataset Checksum Verified:",
        quality["dataset_checksum_verified"]
    )

    st.warning(
        "The dataset contains authored synthetic "
        "scenarios. Labels were not independently "
        "verified, and semantic training overlap "
        "was not established."
    )


def render_evaluation_graphs(data):

    st.subheader("Saved Evaluation Graphs")

    graphs = data["graphs"]

    if not graphs:

        st.info(
            "No saved evaluation graphs available."
        )

        return

    st.caption(
        f"{len(graphs)} existing evaluation graphs."
    )

    columns = st.columns(2)

    for index, path in enumerate(graphs):

        with columns[index % 2]:

            title = path.stem.replace(
                "_", " "
            ).title()

            st.markdown(f"**{title}**")

            st.image(
                str(path),
                width="stretch"
            )


def render_risk_limitations(data):

    st.subheader("Evaluation Limitations")

    st.warning(
        "Research Prototype — Not Production Ready."
    )

    st.write(
        "Real-World Accuracy Established:",
        data["real_world_accuracy_established"]
    )

    st.write(
        "Independently Verified Labels:",
        data["independently_verified_labels"]
    )

    st.write(
        "Production Ready:",
        data["production_ready"]
    )

    st.write(
        "The reported accuracy applies only to "
        "the synthetic evaluation dataset."
    )

    st.write(
        "Risk scores are heuristic indicators, "
        "not calibrated fraud probabilities."
    )

    st.write(
        "A low risk score does not establish "
        "that a message or website is safe."
    )

    st.write(
        "Independent real-world testing is "
        "required before production deployment."
    )

    st.caption(
        f"Source: {data['source_file']}"
    )


def render_risk_performance():

    st.header("Combined Risk Engine Performance")

    st.caption(
        "Integrated Text AI, URL AI and "
        "Rule-Based Risk Evaluation"
    )

    try:

        data = load_combined_performance()

    except Exception:

        st.error(
            "Risk performance reports are unavailable "
            "or failed validation."
        )

        return

    st.success(
        "Combined Risk Performance Validation: PASSED"
    )

    tabs = st.tabs([
        "Overview",
        "Confusion Matrix",
        "System Diagnostics",
        "Dataset Details",
        "Evaluation Graphs",
        "Limitations"
    ])

    with tabs[0]:
        render_overview(data)

    with tabs[1]:
        render_confusion_matrix(data)

    with tabs[2]:
        render_processing_performance(data)

    with tabs[3]:
        render_dataset_details(data)

    with tabs[4]:
        render_evaluation_graphs(data)

    with tabs[5]:
        render_risk_limitations(data)
