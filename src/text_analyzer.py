
import json
import joblib
import numpy as np

from pathlib import Path
from functools import lru_cache
from sklearn.svm import LinearSVC
from sklearn.pipeline import Pipeline

BASE_DIR = Path(__file__).resolve().parent.parent

CONFIG_PATH = BASE_DIR / "config/risk_config.json"


# Load configuration and trained model

@lru_cache(maxsize=1)
def load_text_model():

    config = json.loads(
        CONFIG_PATH.read_text()
    )

    text_config = config["text_model"]

    model = joblib.load(
        BASE_DIR / text_config["model_path"]
    )

    vectorizer = joblib.load(
        BASE_DIR / text_config["vectorizer_path"]
    )

    # Support a saved sklearn pipeline

    if isinstance(model, Pipeline):

        vectorizer = model.steps[0][1]
        model = model.steps[-1][1]

    if not isinstance(model, LinearSVC):
        raise TypeError(
            "Expected a trained Linear SVM model"
        )

    assert list(model.classes_) == [0, 1]

    assert (
        model.coef_.shape[1]
        == len(vectorizer.get_feature_names_out())
    )

    return model, vectorizer


# Convert SVM margin into a heuristic index

def calculate_text_risk(margin):

    margin = np.clip(margin, -20, 20)

    score = 100 / (1 + np.exp(-margin))

    return round(float(score), 2)


# Extract influential words and phrases

def extract_explanations(
    features,
    model,
    vectorizer,
    top_n=5
):

    feature_names = (
        vectorizer.get_feature_names_out()
    )

    indices = features.indices
    values = features.data

    coefficients = model.coef_[0]

    contributions = (
        values * coefficients[indices]
    )

    evidence = []

    for index, contribution in zip(
        indices,
        contributions
    ):

        evidence.append({
            "feature": str(feature_names[index]),
            "contribution": round(
                float(contribution), 4
            ),
            "direction": (
                "spam"
                if contribution > 0
                else "ham"
            )
        })

    spam_indicators = sorted(
        [
            item for item in evidence
            if item["contribution"] > 0
        ],
        key=lambda item: item["contribution"],
        reverse=True
    )[:top_n]

    ham_indicators = sorted(
        [
            item for item in evidence
            if item["contribution"] < 0
        ],
        key=lambda item: item["contribution"]
    )[:top_n]

    return spam_indicators, ham_indicators


# Main text analysis function

def analyze_text(text):

    if not isinstance(text, str):

        raise TypeError(
            "Input must be a string"
        )

    text = text.strip()

    if not text:

        return {
            "status": "no_input",
            "prediction": None,
            "text_risk_score": None,
            "message": "No text provided"
        }

    model, vectorizer = load_text_model()

    features = vectorizer.transform([text])

    # Handle text with no recognized features

    if features.nnz == 0:

        return {
            "status": "insufficient_evidence",
            "prediction": None,
            "text_risk_score": None,
            "message": (
                "No recognized vocabulary features"
            )
        }

    prediction = int(
        model.predict(features)[0]
    )

    margin = float(
        model.decision_function(features)[0]
    )

    risk_score = calculate_text_risk(margin)

    spam_indicators, ham_indicators = (
        extract_explanations(
            features,
            model,
            vectorizer
        )
    )

    result = {
        "status": "completed",

        "model": "Linear SVM",

        "prediction": prediction,

        "classification": (
            "SPAM SUSPECTED"
            if prediction == 1
            else "HAM PREDICTED"
        ),

        "decision_margin": round(margin, 6),

        "text_risk_score": risk_score,

        "score_type": "heuristic_index",

        "recognized_features": int(features.nnz),

        "spam_indicators": spam_indicators,

        "ham_indicators": ham_indicators,

        "calibrated_probability": False,

        "limitations": (
            "Trained on SMS spam data. "
            "Does not confirm fraud or safety."
        )
    }

    return result


# Interactive command-line testing

if __name__ == "__main__":

    print("\n===== AI TEXT ANALYSIS MODULE =====")

    print("Model: Linear SVM")
    print("Type 'exit' to stop.")

    while True:

        text = input("\nEnter Message: ")

        if text.strip().lower() == "exit":

            print("\nText Analyzer Stopped.")
            break

        try:

            result = analyze_text(text)

            print("\n===== ANALYSIS RESULT =====")

            print(
                json.dumps(
                    result,
                    indent=4,
                    ensure_ascii=False
                )
            )

        except Exception as error:

            print("Analysis Error:", error)
