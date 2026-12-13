import math

import streamlit as st
import plotly.graph_objects as go

from utils.performance_loader import (
    load_category_performance,
    load_risk_engine_performance
)


COUNT_FIELDS = (
    "total_samples",
    "correct_predictions",
    "false_positives",
    "false_negatives",
    "abstained",
    "errors"
)


def validate_count(value, name):

    value = float(value)

    if (
        not math.isfinite(value)
        or value < 0
        or not value.is_integer()
    ):
        raise ValueError(
            f"Invalid count: {name}"
        )

    return int(value)


def validate_percentage(value, name):

    value = float(value)

    if not math.isfinite(value) or not 0 <= value <= 100:

        raise ValueError(
            f"Invalid percentage: {name}"
        )

    return value


def load_category_analysis():

    raw_rows = load_category_performance()

    risk = load_risk_engine_performance()

    if not raw_rows:
        raise ValueError("Category report is empty.")

    categories = []
    seen = set()

    for row in raw_rows:

        name = row["category"].strip()

        if not name or name in seen:
            raise ValueError(
                "Invalid or duplicate category."
            )

        seen.add(name)

        record = {
            "category": name,

            "display_name": name.replace(
                "_", " "
            ).title()
        }

        for field in COUNT_FIELDS:

            record[field] = validate_count(
                row[field], field
            )

        total = record["total_samples"]

        if total <= 0:
            raise ValueError(
                "Empty evaluation category."
            )

        correct = record["correct_predictions"]
        fp = record["false_positives"]
        fn = record["false_negatives"]
        abstained = record["abstained"]
        errors = record["errors"]

        if correct + fp + fn + abstained + errors != total:

            raise ValueError(
                f"Category count mismatch: {name}"
            )

        accuracy = validate_percentage(
            row["accuracy_percent"],
            "Category Accuracy"
        )

        expected = correct / total * 100

        if abs(accuracy - expected) > 0.02:

            raise ValueError(
                f"Accuracy mismatch: {name}"
            )

        raw_score = row[
            "average_risk_score"
        ].strip()

        average_score = (
            validate_percentage(
                raw_score,
                "Average Risk Score"
            )
            if raw_score else None
        )

        record["accuracy_percent"] = accuracy

        record["average_risk_score"] = average_score

        record["misclassifications"] = fp + fn

        record["incorrect_or_unclassified"] = (
            total - correct
        )

        categories.append(record)

    totals = {
        field: sum(
            row[field]
            for row in categories
        )
        for field in COUNT_FIELDS
    }

    matrix = risk["confusion_matrix"]
    metrics = risk["metrics"]

    expected_totals = {
        "total_samples":
            risk["dataset_quality"]["total_samples"],

        "correct_predictions":
            metrics["correct_predictions"],

        "false_positives":
            matrix["false_positives"],

        "false_negatives":
            matrix["false_negatives"]
    }

    for field, expected in expected_totals.items():

        if totals[field] != expected:

            raise ValueError(
                f"Aggregate mismatch: {field}"
            )

    totals["misclassifications"] = (
        totals["false_positives"]
        + totals["false_negatives"]
    )

    totals["incorrect_or_unclassified"] = (
        totals["total_samples"]
        - totals["correct_predictions"]
    )

    if (
        totals["misclassifications"]
        != metrics["incorrect_predictions"]
    ):

        raise ValueError(
            "Aggregate error count mismatch."
        )

    priorities = sorted(
        categories,
        key=lambda row: (
            -row["false_negatives"],
            -row["misclassifications"],
            row["accuracy_percent"]
        )
    )

    return {
        "categories": categories,
        "totals": totals,
        "priorities": priorities,
        "category_count": len(categories),

        "near_threshold_errors":
            risk["error_analysis"][
                "near_threshold_errors"
            ],

        "reported_highest_priority":
            risk["error_analysis"][
                "highest_improvement_priority"
            ],

        "dataset_type": risk["dataset_type"],
        "validation_status": "PASSED"
    }


def style_chart(fig, height=420):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=height,
        margin=dict(l=30, r=30, t=60, b=40)
    )

    return fig


def render_category_overview(data):

    st.subheader("Category Performance Overview")

    totals = data["totals"]

    columns = st.columns(4)

    columns[0].metric(
        "Categories",
        data["category_count"]
    )

    columns[1].metric(
        "Total Samples",
        totals["total_samples"]
    )

    columns[2].metric(
        "Correct Predictions",
        totals["correct_predictions"]
    )

    columns[3].metric(
        "Misclassifications",
        totals["misclassifications"]
    )

    columns = st.columns(3)

    columns[0].metric(
        "False Positives",
        totals["false_positives"]
    )

    columns[1].metric(
        "False Negatives",
        totals["false_negatives"]
    )

    columns[2].metric(
        "Near-Threshold Errors",
        data["near_threshold_errors"]
    )

    st.warning(
        "Category results are based on a small "
        "synthetic benchmark, not independently "
        "verified real-world fraud samples."
    )


def render_category_accuracy(data):

    st.subheader("Category-wise Accuracy")

    minimum, maximum = st.slider(
        "Accuracy Filter (%)",
        min_value=0,
        max_value=100,
        value=(0, 100),
        key="category_accuracy_filter"
    )

    rows = [
        row for row in data["categories"]
        if minimum <= row["accuracy_percent"] <= maximum
    ]

    if not rows:

        st.info(
            "No categories match the selected filter."
        )

        return

    rows.sort(
        key=lambda row: row["accuracy_percent"],
        reverse=True
    )

    colors = []

    for row in rows:

        score = row["accuracy_percent"]

        if score >= 90:
            colors.append("#22C55E")

        elif score >= 70:
            colors.append("#F59E0B")

        else:
            colors.append("#EF4444")

    fig = go.Figure(go.Bar(
        x=[
            row["accuracy_percent"]
            for row in rows
        ],
        y=[
            row["display_name"]
            for row in rows
        ],
        orientation="h",
        marker_color=colors,
        text=[
            f"{row['accuracy_percent']:.2f}%"
            for row in rows
        ],
        textposition="outside",
        customdata=[
            [
                row["correct_predictions"],
                row["total_samples"]
            ]
            for row in rows
        ],
        hovertemplate=(
            "%{y}<br>"
            "Accuracy: %{x:.2f}%<br>"
            "Correct: %{customdata[0]}"
            "/%{customdata[1]}"
            "<extra></extra>"
        )
    ))

    fig.update_layout(
        title="Accuracy by Evaluation Category",
        xaxis=dict(
            range=[0, 115],
            title="Accuracy (%)"
        )
    )

    fig.update_yaxes(
        autorange="reversed"
    )

    st.plotly_chart(
        style_chart(
            fig,
            max(350, len(rows) * 45 + 100)
        ),
        width="stretch"
    )

    st.dataframe(
        [
            {
                "Category": row["display_name"],
                "Samples": row["total_samples"],
                "Correct": row["correct_predictions"],
                "Accuracy (%)": row["accuracy_percent"],
                "Average Risk Score":
                    row["average_risk_score"]
            }
            for row in rows
        ],
        hide_index=True,
        width="stretch"
    )

    st.caption(
        "Chart colors are display bands only, "
        "not statistical confidence levels."
    )


def render_error_distribution(data):

    st.subheader("Category-wise Error Distribution")

    rows = sorted(
        data["categories"],
        key=lambda row: row["misclassifications"],
        reverse=True
    )

    show_all = st.checkbox(
        "Include categories without errors",
        value=False,
        key="category_show_all_errors"
    )

    if not show_all:

        rows = [
            row for row in rows
            if row["misclassifications"] > 0
        ]

    if not rows:

        st.info("No classification errors available.")

        return

    fig = go.Figure()

    for key, label, color in [
        (
            "false_positives",
            "False Positives",
            "#F59E0B"
        ),
        (
            "false_negatives",
            "False Negatives",
            "#EF4444"
        )
    ]:

        fig.add_trace(go.Bar(
            name=label,
            x=[
                row[key]
                for row in rows
            ],
            y=[
                row["display_name"]
                for row in rows
            ],
            orientation="h",
            marker_color=color,
            text=[
                row[key]
                for row in rows
            ],
            textposition="auto"
        ))

    fig.update_layout(
        title="False Positives and False Negatives",
        barmode="stack",
        xaxis_title="Number of Errors"
    )

    fig.update_yaxes(
        autorange="reversed"
    )

    st.plotly_chart(
        style_chart(
            fig,
            max(350, len(rows) * 45 + 100)
        ),
        width="stretch"
    )

    totals = data["totals"]

    fig = go.Figure(go.Pie(
        labels=[
            "False Positives",
            "False Negatives"
        ],
        values=[
            totals["false_positives"],
            totals["false_negatives"]
        ],
        hole=0.65,
        marker=dict(
            colors=["#F59E0B", "#EF4444"]
        )
    ))

    fig.update_layout(
        title="Overall Misclassification Distribution"
    )

    st.plotly_chart(
        style_chart(fig, 340),
        width="stretch"
    )

    st.caption(
        "False negatives represent missed scam "
        "samples. False positives represent "
        "incorrectly flagged legitimate samples."
    )


def render_improvement_priorities(data):

    st.subheader("Model Improvement Priorities")

    st.warning(
        "Reported highest improvement priority: "
        + data["reported_highest_priority"]
        .replace("_", " ").title()
    )

    rows = [
        row for row in data["priorities"]
        if row["misclassifications"] > 0
    ]

    for rank, row in enumerate(rows, 1):

        with st.container(border=True):

            left, right = st.columns([3, 1])

            with left:

                st.markdown(
                    f"**Priority {rank}: "
                    f"{row['display_name']}**"
                )

                st.write(
                    f"False Negatives: "
                    f"{row['false_negatives']} | "
                    f"False Positives: "
                    f"{row['false_positives']}"
                )

                if row["false_negatives"] > 0:

                    st.caption(
                        "Review missed scam samples "
                        "and collect independent "
                        "representative examples."
                    )

                if row["false_positives"] > 0:

                    st.caption(
                        "Review legitimate examples "
                        "incorrectly flagged."
                    )

            with right:

                st.metric(
                    "Accuracy",
                    f"{row['accuracy_percent']:.2f}%"
                )

    st.info(
        "Priority ordering is a review heuristic: "
        "false negatives first, followed by total "
        "misclassifications and lower accuracy."
    )

    st.caption(
        "Suggested review actions are not "
        "independently verified root causes. "
        "No automatic retraining or threshold "
        "adjustment is performed."
    )


def render_category_details(data):

    st.subheader("Detailed Category Evaluation")

    options = [
        row["category"]
        for row in data["categories"]
    ]

    selected = st.selectbox(
        "Select Evaluation Category",
        options,
        format_func=lambda value: (
            value.replace("_", " ").title()
        ),
        key="category_detail_selection"
    )

    row = next(
        item for item in data["categories"]
        if item["category"] == selected
    )

    columns = st.columns(3)

    columns[0].metric(
        "Accuracy",
        f"{row['accuracy_percent']:.2f}%"
    )

    columns[1].metric(
        "Total Samples",
        row["total_samples"]
    )

    columns[2].metric(
        "Average Risk Score",
        (
            f"{row['average_risk_score']:.2f}/100"
            if row["average_risk_score"] is not None
            else "Unavailable"
        )
    )

    st.progress(
        row["accuracy_percent"] / 100
    )

    st.dataframe(
        [
            {
                "Metric": label,
                "Count": row[key]
            }
            for label, key in [
                ("Correct Predictions", "correct_predictions"),
                ("False Positives", "false_positives"),
                ("False Negatives", "false_negatives"),
                ("Abstained", "abstained"),
                ("Execution Errors", "errors")
            ]
        ],
        hide_index=True,
        width="stretch"
    )

    st.caption(
        "Only aggregate evaluation statistics "
        "are displayed. Original messages and "
        "raw URLs are not loaded by this component."
    )


def render_category_performance():

    st.header("Category-wise Error Analysis")

    st.caption(
        "Evaluation weaknesses and model "
        "improvement priorities."
    )

    try:

        data = load_category_analysis()

    except Exception:

        st.error(
            "Category evaluation data is unavailable "
            "or failed validation."
        )

        return

    st.success(
        "Category Performance Validation: PASSED"
    )

    render_category_overview(data)

    tabs = st.tabs([
        "Category Accuracy",
        "Error Distribution",
        "Improvement Priorities",
        "Category Details"
    ])

    with tabs[0]:
        render_category_accuracy(data)

    with tabs[1]:
        render_error_distribution(data)

    with tabs[2]:
        render_improvement_priorities(data)

    with tabs[3]:
        render_category_details(data)

    st.divider()

    st.caption(
        "Source: category_performance.csv and "
        "final_risk_evaluation.json | "
        "Research Prototype"
    )
