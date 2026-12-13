import math

import streamlit as st
import plotly.graph_objects as go

from utils.performance_loader import (
    BASE_DIR,
    REPORTS_DIR,
    load_json_report,
    load_csv_report
)


URL_DIR = REPORTS_DIR / "url_v2"

INDEPENDENT_DIR = (
    URL_DIR / "independent_test"
)

METRICS = {
    "accuracy": "Accuracy",
    "precision": "Precision",
    "recall": "Recall",
    "f1_score": "F1-Score",
    "balanced_accuracy": "Balanced Accuracy",
    "roc_auc": "ROC-AUC",
    "false_positive_rate": "False Positive Rate",
    "false_negative_rate": "False Negative Rate"
}

MATRIX_FIELDS = (
    "true_negatives",
    "false_positives",
    "false_negatives",
    "true_positives"
)


def validate_fraction(value, name):

    value = float(value)

    if not math.isfinite(value):
        raise ValueError(f"Non-finite metric: {name}")

    if not 0 <= value <= 1:
        raise ValueError(f"Invalid metric: {name}")

    return value


def validate_evaluation(row):

    result = dict(row)

    for metric in METRICS:

        result[metric] = validate_fraction(
            row[metric], metric
        )

    result["threshold"] = validate_fraction(
        row["threshold"], "threshold"
    )

    for field in MATRIX_FIELDS + ("samples",):

        value = float(row[field])

        if (
            not math.isfinite(value)
            or value < 0
            or not value.is_integer()
        ):
            raise ValueError(
                f"Invalid count: {field}"
            )

        result[field] = int(value)

    tn = result["true_negatives"]
    fp = result["false_positives"]
    fn = result["false_negatives"]
    tp = result["true_positives"]

    total = tn + fp + fn + tp

    if total != result["samples"] or total == 0:
        raise ValueError("Sample count mismatch.")

    def divide(a, b):

        if b == 0:
            raise ValueError("Undefined metric.")

        return a / b

    expected = {
        "accuracy": divide(tp + tn, total),
        "precision": divide(tp, tp + fp),
        "recall": divide(tp, tp + fn),
        "f1_score": divide(
            2 * tp, 2 * tp + fp + fn
        ),
        "balanced_accuracy": (
            divide(tp, tp + fn)
            + divide(tn, tn + fp)
        ) / 2,
        "false_positive_rate": divide(
            fp, tn + fp
        ),
        "false_negative_rate": divide(
            fn, tp + fn
        )
    }

    for key, value in expected.items():

        if abs(result[key] - value) > 0.00001:
            raise ValueError(
                f"Metric consistency failed: {key}"
            )

    return result


def load_feature_importance(path):

    rows = load_csv_report(path)

    features = []

    for row in rows:

        features.append({
            "feature": row["feature"],
            "importance": validate_fraction(
                row["importance"],
                "Feature Importance"
            )
        })

    if not features:
        raise ValueError(
            "Feature importance report is empty."
        )

    if len({
        row["feature"] for row in features
    }) != len(features):
        raise ValueError("Duplicate features.")

    total = sum(
        row["importance"] for row in features
    )

    if abs(total - 1.0) > 0.001:
        raise ValueError(
            "Feature importance total mismatch."
        )

    return sorted(
        features,
        key=lambda row: row["importance"],
        reverse=True
    )


def load_url_performance():

    v1 = load_json_report(
        REPORTS_DIR / "url_model_results.json"
    )

    v2 = load_json_report(
        URL_DIR / "url_model_results_v2.json"
    )

    selection = load_json_report(
        URL_DIR / "final_url_model_selection.json"
    )

    comparison = load_json_report(
        INDEPENDENT_DIR
        / "v1_vs_v2_comparison.json"
    )

    dataset = load_json_report(
        INDEPENDENT_DIR
        / "independent_dataset_summary.json"
    )

    config = load_json_report(
        BASE_DIR / "models/url_model_config.json"
    )

    csv_comparison = load_csv_report(
        INDEPENDENT_DIR
        / "v1_vs_v2_comparison.csv"
    )

    evaluations = [
        validate_evaluation(row)
        for row in comparison["results"]
    ]

    csv_evaluations = [
        validate_evaluation(row)
        for row in csv_comparison
    ]

    def index_records(records):

        indexed = {}

        for row in records:

            key = (
                row["model"],
                row["dataset"]
            )

            if key in indexed:
                raise ValueError(
                    "Duplicate evaluation record."
                )

            indexed[key] = row

        return indexed

    json_index = index_records(evaluations)
    csv_index = index_records(csv_evaluations)

    if json_index.keys() != csv_index.keys():
        raise ValueError(
            "JSON and CSV evaluation mismatch."
        )

    for key, row in json_index.items():

        other = csv_index[key]

        for field in (
            tuple(METRICS)
            + MATRIX_FIELDS
            + ("samples", "threshold")
        ):

            if abs(row[field] - other[field]) > 0.000001:
                raise ValueError(
                    f"JSON/CSV mismatch: {field}"
                )

    independent = [
        row for row in evaluations
        if "independent" in row["dataset"].lower()
    ]

    independent_models = {
        row["model"]: row
        for row in independent
    }

    if (
        len(independent) != 2
        or set(independent_models) != {"V1", "V2"}
    ):
        raise ValueError(
            "Independent evaluation records missing."
        )

    for row in independent:

        if row["samples"] != dataset["total_samples"]:
            raise ValueError(
                "Independent dataset size mismatch."
            )

        if (
            row["true_negatives"]
            + row["false_positives"]
            != dataset["legitimate_candidates"]
        ):
            raise ValueError(
                "Legitimate candidate count mismatch."
            )

        if (
            row["true_positives"]
            + row["false_negatives"]
            != dataset["phishing_samples"]
        ):
            raise ValueError(
                "Phishing sample count mismatch."
            )

    active = independent_models["V2"]

    selection_metrics = {
        "accuracy": "independent_test_accuracy",
        "precision": "independent_test_precision",
        "recall": "independent_test_recall",
        "f1_score": "independent_test_f1",
        "balanced_accuracy": "independent_balanced_accuracy",
        "roc_auc": "independent_roc_auc",
        "false_positive_rate": "independent_false_positive_rate"
    }

    for metric, field in selection_metrics.items():

        if abs(
            active[metric] - float(selection[field])
        ) > 0.000001:
            raise ValueError(
                f"Model selection mismatch: {metric}"
            )

    if config["model_version"] != selection["model_version"]:
        raise ValueError("Model version mismatch.")

    if config["active_url_model"] != selection["model_file"]:
        raise ValueError("Active model path mismatch.")

    if config["model_sha256"] != selection["model_sha256"]:
        raise ValueError("Recorded checksum mismatch.")

    threshold = validate_fraction(
        config["threshold"], "Active Threshold"
    )

    if threshold != selection["classification_threshold"]:
        raise ValueError("Threshold mismatch.")

    for row in independent:

        if row["threshold"] != threshold:
            raise ValueError(
                "Independent threshold mismatch."
            )

    if config["allow_automatic_blocking"] is not False:
        raise ValueError(
            "Unexpected automatic blocking setting."
        )

    if config["require_user_warning"] is not True:
        raise ValueError(
            "Required warning setting missing."
        )

    if selection["production_ready"] is not False:
        raise ValueError(
            "Unexpected production readiness."
        )

    features_v1 = load_feature_importance(
        REPORTS_DIR / "url_feature_importance.csv"
    )

    features_v2 = load_feature_importance(
        URL_DIR / "url_feature_importance_v2.csv"
    )

    if len(features_v2) != selection["numerical_features"]:
        raise ValueError(
            "V2 feature count mismatch."
        )

    return {
        "v1_original": v1,
        "v2_validation": v2,
        "selection": selection,
        "dataset": dataset,
        "config": config,
        "evaluations": evaluations,
        "independent": independent_models,
        "features_v1": features_v1,
        "features_v2": features_v2,
        "validation_status": "PASSED"
    }


def style_chart(fig, height=380):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=height,
        margin=dict(l=30, r=20, t=60, b=40)
    )

    return fig


def render_independent_comparison(data):

    st.subheader("Independent Model Evaluation")

    st.warning(
        "Provisional labels. This dataset was used "
        "for model selection and is not a fresh "
        "final test set."
    )

    v1 = data["independent"]["V1"]
    v2 = data["independent"]["V2"]

    columns = st.columns(3)

    for column, metric in zip(
        columns,
        ("accuracy", "balanced_accuracy", "recall")
    ):

        column.metric(
            METRICS[metric],
            f"{v2[metric] * 100:.2f}%"
        )

    columns = st.columns(3)

    for column, metric in zip(
        columns,
        ("precision", "f1_score", "roc_auc")
    ):

        column.metric(
            METRICS[metric],
            f"{v2[metric] * 100:.2f}%"
        )

    fig = go.Figure()

    keys = list(METRICS)

    for row, color in [
        (v1, "#94A3B8"),
        (v2, "#38BDF8")
    ]:

        fig.add_trace(go.Bar(
            name=row["model"],
            x=[METRICS[key] for key in keys],
            y=[row[key] * 100 for key in keys],
            marker_color=color,
            hovertemplate=(
                "%{x}<br>%{y:.2f}%"
                "<extra></extra>"
            )
        ))

    fig.update_layout(
        title="V1 vs V2 — Independent Dataset",
        barmode="group",
        yaxis=dict(
            range=[0, 105],
            title="Performance (%)"
        )
    )

    st.plotly_chart(
        style_chart(fig, 450),
        width="stretch"
    )

    rows = []

    for key, label in METRICS.items():

        rows.append({
            "Metric": label,
            "V1 (%)": round(v1[key] * 100, 2),
            "V2 (%)": round(v2[key] * 100, 2),
            "Change (pp)": round(
                (v2[key] - v1[key]) * 100, 2
            )
        })

    st.dataframe(
        rows,
        hide_index=True,
        width="stretch"
    )

    left, right = st.columns(2)

    left.metric(
        "Accuracy Improvement",
        f"{(v2['accuracy'] - v1['accuracy']) * 100:+.2f} pp"
    )

    right.metric(
        "False Positive Rate Reduction",
        f"{(v1['false_positive_rate'] - v2['false_positive_rate']) * 100:.2f} pp"
    )

    st.warning(
        f"V2 False Positive Rate: "
        f"{v2['false_positive_rate'] * 100:.2f}%. "
        "Legitimate URLs may be incorrectly flagged."
    )


def render_confusion_matrix(data):

    st.subheader("Independent Confusion Matrix")

    version = st.radio(
        "Select Model",
        ["V1", "V2"],
        index=1,
        horizontal=True,
        key="url_matrix_version"
    )

    row = data["independent"][version]

    tn = row["true_negatives"]
    fp = row["false_positives"]
    fn = row["false_negatives"]
    tp = row["true_positives"]

    labels = ["Legitimate", "Phishing"]

    fig = go.Figure(go.Heatmap(
        z=[[tn, fp], [fn, tp]],
        x=labels,
        y=labels,
        text=[
            [f"TN: {tn}", f"FP: {fp}"],
            [f"FN: {fn}", f"TP: {tp}"]
        ],
        texttemplate="%{text}",
        textfont=dict(size=20),
        colorscale="Blues",
        showscale=False,
        hovertemplate=(
            "Actual: %{y}<br>"
            "Predicted: %{x}<br>"
            "Count: %{z}<extra></extra>"
        )
    ))

    fig.update_layout(
        title=f"Random Forest {version}",
        xaxis_title="Predicted Classification",
        yaxis_title="Actual Classification"
    )

    fig.update_yaxes(autorange="reversed")

    st.plotly_chart(
        style_chart(fig),
        width="stretch"
    )

    columns = st.columns(3)

    columns[0].metric(
        "Total Samples", row["samples"]
    )

    columns[1].metric(
        "Correct Predictions", tn + tp
    )

    columns[2].metric(
        "Incorrect Predictions", fp + fn
    )

    st.caption(
        "Counts are relative to provisional "
        "dataset labels."
    )


def render_internal_evaluations(data):

    st.subheader("Internal Model Evaluation")

    st.info(
        "V1 original test and V2 validation "
        "use different evaluation datasets."
    )

    v1 = data["v1_original"]
    v2 = data["v2_validation"]

    rows = []

    for key in (
        "accuracy",
        "precision",
        "recall",
        "f1_score",
        "roc_auc"
    ):

        rows.append({
            "Metric": METRICS[key],
            "V1 Original Test (%)": round(
                float(v1[key]) * 100, 2
            ),
            "V2 Validation (%)": round(
                float(v2[key]) * 100, 2
            )
        })

    st.dataframe(
        rows,
        hide_index=True,
        width="stretch"
    )

    left, right = st.columns(2)

    left.metric(
        "V1 Test Samples",
        v1["test_samples"]
    )

    right.metric(
        "V2 Validation Samples",
        v2["validation_samples"]
    )

    st.subheader("Dataset Bias Analysis")

    candidates = v2["new_legitimate_candidates"]
    original = v2["original_legitimate_samples"]

    left, right = st.columns(2)

    left.metric(
        "New Candidate Label Agreement",
        f"{candidates['label_agreement'] * 100:.2f}%"
    )

    right.metric(
        "Original Legitimate Accuracy",
        f"{original['accuracy'] * 100:.2f}%"
    )

    st.warning(
        "The large performance difference indicates "
        "a dataset generalization problem. "
        "New candidate labels are provisional."
    )


def render_feature_importance(data):

    st.subheader("Random Forest Feature Importance")

    version = st.radio(
        "Feature Importance Model",
        ["V1", "V2"],
        index=1,
        horizontal=True,
        key="url_feature_version"
    )

    features = data[
        "features_v1"
        if version == "V1"
        else "features_v2"
    ]

    st.metric(
        "Numerical Features",
        len(features)
    )

    limit = st.slider(
        "Number of Features",
        min_value=1,
        max_value=len(features),
        value=min(15, len(features)),
        key="url_feature_count"
    )

    selected = features[:limit]

    fig = go.Figure(go.Bar(
        x=[
            row["importance"] * 100
            for row in selected
        ],
        y=[
            row["feature"]
            for row in selected
        ],
        orientation="h",
        marker_color="#38BDF8",
        text=[
            f"{row['importance'] * 100:.2f}%"
            for row in selected
        ],
        textposition="auto"
    ))

    fig.update_layout(
        title=f"{version} Feature Importance",
        xaxis_title="Relative Importance (%)"
    )

    fig.update_yaxes(autorange="reversed")

    st.plotly_chart(
        style_chart(
            fig, max(350, limit * 30 + 100)
        ),
        width="stretch"
    )

    st.dataframe(
        [
            {
                "Feature": row["feature"],
                "Importance (%)": round(
                    row["importance"] * 100, 4
                )
            }
            for row in features
        ],
        hide_index=True,
        width="stretch"
    )

    st.caption(
        "Random Forest feature importance is "
        "not a causal explanation or an individual "
        "URL risk contribution."
    )


def render_dataset_and_config(data):

    st.subheader("Independent Dataset")

    dataset = data["dataset"]

    columns = st.columns(4)

    columns[0].metric(
        "Total Samples",
        dataset["total_samples"]
    )

    columns[1].metric(
        "Legitimate Candidates",
        dataset["legitimate_candidates"]
    )

    columns[2].metric(
        "Phishing Samples",
        dataset["phishing_samples"]
    )

    columns[3].metric(
        "Unique Domains",
        dataset["unique_domains"]
    )

    fig = go.Figure(go.Pie(
        labels=[
            "Legitimate Candidates",
            "Phishing Samples"
        ],
        values=[
            dataset["legitimate_candidates"],
            dataset["phishing_samples"]
        ],
        hole=0.65,
        marker=dict(
            colors=["#38BDF8", "#F97316"]
        )
    ))

    fig.update_layout(
        title="Independent Dataset Distribution"
    )

    st.plotly_chart(
        style_chart(fig, 330),
        width="stretch"
    )

    with st.expander("Dataset Quality Details"):
        st.json(dataset)

    st.subheader("Active Model Configuration")

    selection = data["selection"]
    config = data["config"]

    st.success(
        f"Active Model: {selection['selected_model']}"
    )

    columns = st.columns(3)

    columns[0].metric(
        "Model Version",
        config["model_version"]
    )

    columns[1].metric(
        "Decision Trees",
        selection["decision_trees"]
    )

    columns[2].metric(
        "Classification Threshold",
        config["threshold"]
    )

    st.write(
        "Selection Status:",
        selection["selection_status"]
    )

    st.write(
        "Selection Reason:",
        selection["selection_reason"]
    )

    with st.expander("Model Configuration"):
        st.json(config)

    st.caption(
        "Configuration consistency is checked. "
        "This component does not rehash the "
        "model binary or dataset."
    )


def render_url_limitations(data):

    st.subheader("Model Limitations and Safety")

    st.warning(
        "Research Prototype — Not Production Ready."
    )

    selection = data["selection"]

    rows = [
        {
            "Safety / Evaluation Property":
                "Independently Verified Labels",
            "Status": selection[
                "independent_labels_verified"
            ]
        },
        {
            "Safety / Evaluation Property":
                "Independent Set Used for Selection",
            "Status": selection[
                "independent_test_used_for_model_selection"
            ]
        },
        {
            "Safety / Evaluation Property":
                "Fresh Final Test Required",
            "Status": selection[
                "fresh_final_test_required"
            ]
        },
        {
            "Safety / Evaluation Property":
                "Calibrated Probability",
            "Status": selection[
                "probability_calibrated"
            ]
        },
        {
            "Safety / Evaluation Property":
                "Automatic Blocking",
            "Status": data["config"][
                "allow_automatic_blocking"
            ]
        },
        {
            "Safety / Evaluation Property":
                "Production Ready",
            "Status": selection[
                "production_ready"
            ]
        }
    ]

    st.dataframe(
        rows,
        hide_index=True,
        width="stretch"
    )

    st.write(
        "URL classification uses offline structural "
        "features and does not visit websites."
    )

    st.write(
        "Low model risk does not verify website safety."
    )

    st.write(
        "High recall does not eliminate false negatives."
    )

    st.write(
        "Fresh independently verified evaluation "
        "data is required before production use."
    )


def render_url_performance():

    st.header("AI URL Detection Performance")

    st.caption(
        "Random Forest V1 and V2 — "
        "Phishing URL Classification"
    )

    try:

        data = load_url_performance()

    except Exception:

        st.error(
            "URL performance reports are unavailable "
            "or failed validation."
        )

        return

    st.success(
        "URL Performance Data Validation: PASSED"
    )

    tabs = st.tabs([
        "V1 vs V2",
        "Confusion Matrix",
        "Internal Evaluation",
        "Feature Importance",
        "Dataset & Configuration",
        "Limitations"
    ])

    with tabs[0]:
        render_independent_comparison(data)

    with tabs[1]:
        render_confusion_matrix(data)

    with tabs[2]:
        render_internal_evaluations(data)

    with tabs[3]:
        render_feature_importance(data)

    with tabs[4]:
        render_dataset_and_config(data)

    with tabs[5]:
        render_url_limitations(data)
