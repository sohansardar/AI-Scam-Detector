
import joblib
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)
from sklearn.model_selection import StratifiedKFold
from sklearn.model_selection import cross_validate
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.base import clone

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "models"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

print("\n===== MODEL EVALUATION STARTED =====\n")

# Load processed dataset
data = joblib.load(MODEL_DIR / "processed_data.pkl")

X_test = data["X_test"]
y_test = data["y_test"]

# Load original cleaned text for cross-validation
df = pd.read_csv(BASE_DIR / "data" / "cleaned_dataset.csv")

X_train_text, _, y_train, _ = train_test_split(
    df["message"],
    df["target"],
    test_size=0.20,
    random_state=42,
    stratify=df["target"]
)

vectorizer = joblib.load(
    MODEL_DIR / "tfidf_vectorizer.pkl"
)

# Available models
model_names = [
    "naive_bayes",
    "logistic_regression",
    "linear_svm"
]

results = []

cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

# Compare models using training data only
for model_name in model_names:

    print(f"\nEvaluating: {model_name}")

    model = joblib.load(
        MODEL_DIR / f"{model_name}.pkl"
    )

    pipeline = Pipeline([
        ("tfidf", clone(vectorizer)),
        ("classifier", clone(model))
    ])

    scores = cross_validate(
        pipeline,
        X_train_text,
        y_train,
        cv=cv,
        scoring={
            "accuracy": "accuracy",
            "precision": "precision",
            "recall": "recall",
            "f1": "f1"
        }
    )

    result = {
        "Model": model_name,
        "Accuracy": scores["test_accuracy"].mean(),
        "Precision": scores["test_precision"].mean(),
        "Recall": scores["test_recall"].mean(),
        "F1 Score": scores["test_f1"].mean()
    }

    results.append(result)

    for metric in [
        "Accuracy", "Precision", "Recall", "F1 Score"
    ]:
        print(f"{metric}: {result[metric]:.4f}")

# Create comparison report
results_df = pd.DataFrame(results)

results_df = results_df.sort_values(
    by="F1 Score",
    ascending=False
)

results_df.to_csv(
    REPORT_DIR / "model_comparison.csv",
    index=False
)

print("\n===== MODEL COMPARISON =====\n")
print(results_df.to_string(index=False))

# Select best model using validation F1-score
best_model_name = results_df.iloc[0]["Model"]

best_model = joblib.load(
    MODEL_DIR / f"{best_model_name}.pkl"
)

print("\nBest Model:", best_model_name)

# Final evaluation on held-out test data
y_pred = best_model.predict(X_test)

accuracy = accuracy_score(y_test, y_pred)
precision = precision_score(
    y_test, y_pred, zero_division=0
)
recall = recall_score(
    y_test, y_pred, zero_division=0
)
f1 = f1_score(
    y_test, y_pred, zero_division=0
)

print("\n===== FINAL TEST RESULTS =====")

print(f"Accuracy:  {accuracy * 100:.2f}%")
print(f"Precision: {precision * 100:.2f}%")
print(f"Recall:    {recall * 100:.2f}%")
print(f"F1 Score:  {f1 * 100:.2f}%")

report = classification_report(
    y_test,
    y_pred,
    labels=[0, 1],
    target_names=["Ham", "Spam"],
    zero_division=0
)

print("\nClassification Report:\n")
print(report)

# Save classification report
(REPORT_DIR / "classification_report.txt").write_text(
    f"Best Model: {best_model_name}\n\n" + report,
    encoding="utf-8"
)

# Generate confusion matrix
cm = confusion_matrix(
    y_test,
    y_pred,
    labels=[0, 1]
)

plt.figure(figsize=(7, 5))

sns.heatmap(
    cm,
    annot=True,
    fmt="d",
    cmap="Blues",
    xticklabels=["Ham", "Spam"],
    yticklabels=["Ham", "Spam"]
)

plt.xlabel("Predicted Label")
plt.ylabel("Actual Label")
plt.title(f"Confusion Matrix - {best_model_name}")
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "confusion_matrix.png",
    dpi=300
)

plt.close()

# Generate model comparison graph
results_df.set_index("Model").plot(
    kind="bar",
    figsize=(10, 6)
)

plt.title("Machine Learning Model Comparison")
plt.ylabel("Validation Score")
plt.ylim(0, 1.05)
plt.xticks(rotation=15)
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "model_comparison.png",
    dpi=300
)

plt.close()

# Save best model
joblib.dump(
    best_model,
    MODEL_DIR / "best_model.pkl"
)

print("\nBest model saved successfully.")
print("Evaluation reports saved successfully.")

print("\n===== MODEL EVALUATION COMPLETED =====")
