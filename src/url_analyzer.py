
import json
import joblib
import hashlib
import pandas as pd
import numpy as np

from pathlib import Path
from functools import lru_cache

from url_features import extract_features
from url_detector import extract_urls, analyze_url

BASE_DIR = Path(__file__).resolve().parent.parent

CONFIG_PATH = BASE_DIR / "config/risk_config.json"


# Load selected URL model

@lru_cache(maxsize=1)
def load_url_model():

    config = json.loads(
        CONFIG_PATH.read_text()
    )

    url_config = config["url_model"]

    active_config = json.loads(
        (
            BASE_DIR / url_config["config_path"]
        ).read_text()
    )

    model_path = (
        BASE_DIR / active_config["active_url_model"]
    )

    # Verify model integrity

    checksum = hashlib.sha256(
        model_path.read_bytes()
    ).hexdigest()

    if checksum != active_config["model_sha256"]:

        raise ValueError(
            "URL model checksum mismatch"
        )

    model_data = joblib.load(model_path)

    model = model_data["model"]
    model.verbose = 0

    feature_names = model_data["feature_names"]

    assert len(feature_names) == 25
    assert list(model.classes_) == [0, 1]

    threshold = active_config["threshold"]

    return model, feature_names, threshold


# Analyze a single URL

def analyze_single_url(url):

    if not isinstance(url, str):

        raise TypeError(
            "URL must be a string"
        )

    url = url.strip()

    if not url:

        return {
            "status": "no_input",
            "url_risk_score": None
        }

    # Extract numerical features

    features = extract_features(url)

    if features is None:

        return {
            "status": "invalid_url",
            "url": url,
            "url_risk_score": None
        }

    # Rule-based analysis

    rule_result = analyze_url(url)

    if "risk_score" not in rule_result:

        return {
            "status": "invalid_url",
            "url": url,
            "url_risk_score": None
        }

    # Load Random Forest V2

    model, feature_names, threshold = (
        load_url_model()
    )

    assert set(features) == set(feature_names)

    X = pd.DataFrame(
        [features],
        columns=feature_names
    )

    assert np.isfinite(
        X.to_numpy(dtype=float)
    ).all()

    # Generate model scores

    probabilities = model.predict_proba(X)[0]

    phishing_index = list(
        model.classes_
    ).index(1)

    phishing_score = float(
        probabilities[phishing_index]
    )

    prediction = int(
        phishing_score >= threshold
    )

    ml_score = phishing_score * 100

    rule_score = float(
        rule_result["risk_score"]
    )

    # Combine ML and rule-based scores

    combined_score = (
        0.70 * ml_score
        + 0.30 * rule_score
    )

    combined_score = round(
        min(100, max(0, combined_score)),
        2
    )

    result = {
        "status": "completed",

        "url": url,

        "domain": rule_result.get("domain"),

        "model": "Random Forest V2",

        "prediction": prediction,

        "classification": (
            "PHISHING SUSPECTED"
            if prediction == 1
            else "LEGITIMATE PREDICTED"
        ),

        "ml_phishing_score": round(
            ml_score, 2
        ),

        "rule_based_score": rule_score,

        "url_risk_score": combined_score,

        "score_type": "heuristic_index",

        "rule_indicators": rule_result.get(
            "reasons", []
        ),

        "calibrated_probability": False,

        "website_visited": False,

        "safety_verified": False,

        "limitations": (
            "Research prototype. "
            "False positives and false negatives "
            "are possible. URL safety is not verified."
        )
    }

    return result


# Analyze URLs extracted from a message

def analyze_urls(text):

    if not isinstance(text, str):

        raise TypeError(
            "Input must be a string"
        )

    urls = list(
        dict.fromkeys(extract_urls(text))
    )

    if not urls:

        return {
            "status": "no_urls_found",
            "url_count": 0,
            "url_risk_score": None,
            "results": []
        }

    results = [
        analyze_single_url(url)
        for url in urls
    ]

    valid_scores = [
        result["url_risk_score"]
        for result in results
        if result.get("url_risk_score") is not None
    ]

    maximum_score = (
        max(valid_scores)
        if valid_scores
        else None
    )

    return {
        "status": (
            "completed"
            if len(valid_scores) == len(urls)
            else "partial_or_invalid"
        ),
        "url_count": len(urls),
        "analyzed_url_count": len(valid_scores),
        "url_risk_score": maximum_score,
        "aggregation_method": "maximum",
        "results": results
    }


# Interactive command-line testing

if __name__ == "__main__":

    print("\n===== AI URL ANALYSIS MODULE =====")

    print("Model: Random Forest V2")
    print("Mode: Offline URL Analysis")
    print("Type 'exit' to stop.")

    while True:

        text = input("\nEnter URL or Message: ")

        if text.strip().lower() == "exit":

            print("\nURL Analyzer Stopped.")
            break

        try:

            result = analyze_urls(text)

            print("\n===== URL ANALYSIS RESULT =====")

            print(
                json.dumps(
                    result,
                    indent=4,
                    ensure_ascii=False
                )
            )

        except Exception as error:

            print("Analysis Error:", error)
