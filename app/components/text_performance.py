import math
import re

import streamlit as st
import plotly.graph_objects as go

from utils.performance_loader import (
    REPORTS_DIR,
    load_csv_report,
    load_json_report
)


MODEL_NAMES = {
    "linear_svm": "Linear SVM",
    "logistic_regression": "Logistic Regression",
    "naive_bayes": "Naive Bayes"
}

METRIC_NAMES = (
    "Accuracy",
    "Precision",
    "Recall",
    "F1 Score"
)


def validate_fraction(value, name):

    value = float(value)

    if not math.isfinite(value):
        raise ValueError(f"Invalid value: {name}")

    if not 0 <= value <= 1:
        raise ValueError(f"Invalid metric range: {name}")

    return value


def validate_loss(value):

    value = float(value)

    if not math.isfinite(value) or value < 0:
        raise ValueError("Invalid loss value.")

    return value


def load_text_performance():

    comparison = load_csv_report(
        REPORTS_DIR / "model_comparison.csv"
    )

    lstm = load_json_report(
        REPORTS_DIR / "lstm_test_results.json"
    )

    history = load_csv_report(
        REPORTS_DIR / "lstm_training_history.csv"
    )

    classification_report = (
        REPORTS_DIR / "classification_report.txt"
    ).read_text(encoding="utf-8")

    models = []

    for row in comparison:

        model_id = row["Model"]

        record = {
            "model_id": model_id,
            "model_name": MODEL_NAMES.get(
                model_id, model_id
            )
        }

        for metric in METRIC_NAMES:

            record[metric] = validate_fraction(
                row[metric], metric
            ) * 100

        models.append(record)

    if len(models) != 3:
        raise ValueError(
            "Unexpected number of ML models."
        )

    if {m["model_id"] for m in models} != set(MODEL_NAMES):
        raise ValueError("Unexpected ML model identifiers.")

    models.sort(
        key=lambda item: item["F1 Score"],
        reverse=True
    )

    match = re.search(
        r"Best Model:\s*(\S+)",
        classification_report
    )

    if not match:
        raise ValueError("Selected model not found.")

    selected_model = match.group(1)

    if selected_model != models[0]["model_id"]:
        raise ValueError(
            "Model selection consistency failed."
        )

    training_history = []

    for epoch, row in enumerate(history, 1):

        training_history.append({
            "epoch": epoch,

            "train_loss": validate_loss(
                row["train_loss"]
            ),

            "val_loss": validate_loss(
                row["val_loss"]
            ),

            "val_accuracy": validate_fraction(
                row["val_accuracy"],
                "Validation Accuracy"
            ) * 100,

            "val_f1": validate_fraction(
                row["val_f1"],
                "Validation F1"
            ) * 100
        })

    best_epoch = lstm["best_epoch"]

    if type(best_epoch) is not int:
        raise ValueError("Invalid best epoch.")

    if not 1 <= best_epoch <= len(training_history):
        raise ValueError("Best epoch outside history.")

    validation_f1 = validate_fraction(
        lstm["validation_f1"],
        "Best Validation F1"
    ) * 100

    epoch_f1 = training_history[
        best_epoch - 1
    ]["val_f1"]

    if abs(epoch_f1 - validation_f1) > 0.01:
        raise ValueError(
            "LSTM best epoch consistency failed."
        )

    if validation_f1 + 0.01 < max(
        row["val_f1"] for row in training_history
    ):
        raise ValueError(
            "Best validation F1 consistency failed."
        )

    lstm_results = {
        "best_epoch": best_epoch,

        "total_epochs": len(training_history),

        "validation_f1": validation_f1,

        "test_accuracy": validate_fraction(
            lstm["test_accuracy"],
            "LSTM Test Accuracy"
        ) * 100,

        "test_f1": validate_fraction(
            lstm["test_f1"],
            "LSTM Test F1"
        ) * 100,

        "test_loss": validate_loss(
            lstm["test_loss"]
        )
    }

    return {
        "models": models,
        "selected_model": selected_model,
        "classification_report": classification_report,
        "lstm_results": lstm_results,
        "training_history": training_history,
        "validation_status": "PASSED"
    }


def style_chart(fig, height=380):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=height,
        margin=dict(l=30, r=20, t=60, b=40),
        legend=dict(orientation="h")
    )

    return fig


def render_ml_comparison(data):

    st.subheader("Machine Learning Model Comparison")

    st.caption(
        "Cross-validation results for SMS "
        "spam/ham classification."
    )

    models = data["models"]

    selected = models[0]

    st.success(
        f"Selected Model: {selected['model_name']} "
        "| Highest cross-validation F1-score"
    )

    columns = st.columns(4)

    for column, metric in zip(
        columns, METRIC_NAMES
    ):

        column.metric(
            metric,
            f"{selected[metric]:.2f}%"
        )

    fig = go.Figure()

    metric_colors = {
        "Accuracy": "#38BDF8",
        "Precision": "#818CF8",
        "Recall": "#F59E0B",
        "F1 Score": "#22C55E"
    }

    for metric in METRIC_NAMES:

        fig.add_trace(go.Bar(
            name=metric,

            x=[
                row["model_name"]
                for row in models
            ],

            y=[
                row[metric]
                for row in models
            ],

            marker_color=metric_colors[metric],

            hovertemplate=(
                "%{x}<br>%{y:.2f}%"
                "<extra></extra>"
            )
        ))

    fig.update_layout(
        title="Cross-Validation Performance",
        barmode="group",
        yaxis=dict(
            range=[0, 105],
            title="Performance (%)"
        )
    )

    st.plotly_chart(
        style_chart(fig),
        width="stretch"
    )

    rows = []

    for model in models:

        rows.append({
            "Model": model["model_name"],

            **{
                metric: round(model[metric], 2)
                for metric in METRIC_NAMES
            },

            "Status": (
                "Selected"
                if model["model_id"]
                == data["selected_model"]
                else "Candidate"
            )
        })

    st.dataframe(
        rows,
        hide_index=True,
        width="stretch"
    )

    st.caption(
        "Model selection is based on F1-score, "
        "not accuracy alone."
    )


def render_classification_report(data):

    st.subheader("Selected Model — Final Test Report")

    st.caption(
        "Held-out SMS classification results. "
        "Separate from cross-validation metrics."
    )

    st.code(
        data["classification_report"],
        language="text"
    )

    st.info(
        "The source classification report contains "
        "rounded metrics. Exact confusion matrix counts "
        "will be displayed only after verification "
        "from evaluation artifacts."
    )


def render_lstm_performance(data):

    st.subheader("Deep Learning — LSTM")

    st.info(
        "Experimental model. Not selected as "
        "the active SMS classification model."
    )

    results = data["lstm_results"]

    columns = st.columns(4)

    columns[0].metric(
        "Test Accuracy",
        f"{results['test_accuracy']:.2f}%"
    )

    columns[1].metric(
        "Test F1-Score",
        f"{results['test_f1']:.2f}%"
    )

    columns[2].metric(
        "Best Epoch",
        results["best_epoch"]
    )

    columns[3].metric(
        "Training Epochs",
        results["total_epochs"]
    )

    left, right = st.columns(2)

    left.metric(
        "Best Validation F1",
        f"{results['validation_f1']:.2f}%"
    )

    right.metric(
        "Test Loss",
        f"{results['test_loss']:.4f}"
    )

    history = data["training_history"]

    epochs = [
        row["epoch"]
        for row in history
    ]

    loss_fig = go.Figure()

    for key, label, color in [
        ("train_loss", "Training Loss", "#38BDF8"),
        ("val_loss", "Validation Loss", "#F97316")
    ]:

        loss_fig.add_trace(go.Scatter(
            x=epochs,

            y=[
                row[key]
                for row in history
            ],

            name=label,
            mode="lines+markers",
            line=dict(color=color, width=3)
        ))

    loss_fig.add_vline(
        x=results["best_epoch"],
        line_dash="dash",
        line_color="#94A3B8",
        annotation_text="Best epoch"
    )

    loss_fig.update_layout(
        title="LSTM Training and Validation Loss",
        xaxis_title="Epoch",
        yaxis_title="Loss"
    )

    st.plotly_chart(
        style_chart(loss_fig),
        width="stretch"
    )

    metric_fig = go.Figure()

    for key, label, color in [
        ("val_accuracy", "Validation Accuracy", "#38BDF8"),
        ("val_f1", "Validation F1-Score", "#22C55E")
    ]:

        metric_fig.add_trace(go.Scatter(
            x=epochs,

            y=[
                row[key]
                for row in history
            ],

            name=label,
            mode="lines+markers",
            line=dict(color=color, width=3)
        ))

    metric_fig.add_vline(
        x=results["best_epoch"],
        line_dash="dash",
        line_color="#94A3B8",
        annotation_text="Best epoch"
    )

    metric_fig.update_layout(
        title="LSTM Validation Performance",
        xaxis_title="Epoch",
        yaxis_title="Performance (%)",
        yaxis=dict(range=[0, 105])
    )

    st.plotly_chart(
        style_chart(metric_fig),
        width="stretch"
    )

    with st.expander("Complete Training History"):

        st.dataframe(
            history,
            hide_index=True,
            width="stretch"
        )


def render_text_performance():

    st.header("AI Text Model Performance")

    st.caption(
        "Machine Learning and Deep Learning "
        "evaluation for SMS spam classification."
    )

    try:

        data = load_text_performance()

    except Exception:

        st.error(
            "Text performance reports are unavailable "
            "or failed validation."
        )

        return

    st.success(
        "Text Performance Data Validation: PASSED"
    )

    tabs = st.tabs([
        "Machine Learning",
        "Final Test Report",
        "Deep Learning",
        "Limitations"
    ])

    with tabs[0]:
        render_ml_comparison(data)

    with tabs[1]:
        render_classification_report(data)

    with tabs[2]:
        render_lstm_performance(data)

    with tabs[3]:

        st.warning(
            "SMS spam classification performance "
            "does not establish real-world fraud "
            "detection accuracy."
        )

        st.write(
            "Cross-validation, validation and held-out "
            "test metrics represent different "
            "evaluation stages."
        )

        st.write(
            "Linear SVM is the selected text model. "
            "LSTM remains experimental."
        )

        st.write(
            "The system does not produce calibrated "
            "fraud probabilities."
        )

        st.write(
            "Production Ready: NO"
        )

        st.caption(
            "Sources: model_comparison.csv, "
            "classification_report.txt, "
            "lstm_test_results.json and "
            "lstm_training_history.csv."
        )
