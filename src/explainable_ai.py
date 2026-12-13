
import json

from risk_engine import analyze_risk


# Component display names

COMPONENT_NAMES = {
    "text_analysis": "AI Text Analysis",
    "url_analysis": "AI URL Analysis",
    "rule_based_analysis": "Rule-Based Analysis"
}


# Calculate component contributions

def explain_components(result):

    scores = result.get(
        "component_scores", {}
    )

    weights = result.get(
        "normalized_weights", {}
    )

    contributions = []

    for name, score in scores.items():

        if score is None:
            continue

        weight = weights.get(name, 0)

        contributions.append({

            "component":
                COMPONENT_NAMES.get(name, name),

            "component_score": score,

            "effective_weight_percent":
                round(weight * 100, 2),

            "risk_contribution":
                round(score * weight, 2)

        })

    return contributions


# Explain text model predictions

def explain_text(result):

    text_result = result.get(
        "text_analysis", {}
    )

    if text_result.get("status") != "completed":

        return {

            "status": text_result.get(
                "status", "unavailable"
            ),

            "explanation":
                "Text model evidence is unavailable."

        }

    return {

        "status": "completed",

        "model": "Linear SVM",

        "classification":
            text_result["classification"],

        "decision_margin":
            text_result["decision_margin"],

        "spam_supporting_features":
            text_result.get("spam_indicators", []),

        "ham_supporting_features":
            text_result.get("ham_indicators", []),

        "explanation": (
            "These features influenced the SMS "
            "spam classifier. They do not "
            "independently establish fraud."
        )

    }


# Explain URL model results

def explain_urls(result):

    url_result = result.get(
        "url_analysis", {}
    )

    explanations = []

    for item in url_result.get("results", []):

        if item.get("status") != "completed":

            explanations.append({

                "status": item.get("status"),

                "explanation":
                    "URL could not be analyzed."

            })

            continue

        explanations.append({

            "domain": item.get("domain"),

            "classification":
                item.get("classification"),

            "ml_phishing_score":
                item.get("ml_phishing_score"),

            "rule_based_score":
                item.get("rule_based_score"),

            "combined_url_score":
                item.get("url_risk_score"),

            "warning_indicators":
                item.get("rule_indicators", []),

            "explanation": (
                "Prediction uses URL structure. "
                "Website content and safety "
                "have not been verified."
            )

        })

    return explanations


# Explain rule-based indicators

def explain_rules(result):

    rule_result = result.get(
        "rule_analysis", {}
    )

    explanations = []

    for rule in rule_result.get(
        "detected_rules", []
    ):

        explanations.append({

            "rule": rule["rule"],

            "reason": rule["description"],

            "matched_evidence": rule["evidence"],

            "rule_points": rule["weight"]

        })

    return explanations


# Generate safety recommendations

def generate_recommendations(result):

    recommendations = []

    risk_level = result.get("risk_level")

    rules = result.get(
        "rule_analysis", {}
    ).get("detected_rules", [])

    rule_names = {
        item["rule"] for item in rules
    }

    if "otp_request" in rule_names:

        recommendations.append(
            "Never disclose your OTP to another person."
        )

    if "credential_request" in rule_names:

        recommendations.append(
            "Do not provide passwords, PINs or "
            "bank details through unsolicited messages."
        )

    if (
        "financial_request" in rule_names
        or "job_offer_payment" in rule_names
    ):

        recommendations.append(
            "Do not make payments until the request "
            "and recipient are independently verified."
        )

    if "job_offer_payment" in rule_names:

        recommendations.append(
            "Verify the job offer through the "
            "company's official recruitment channel."
        )

    if "prize_or_reward" in rule_names:

        recommendations.append(
            "Verify unexpected prize or reward claims "
            "before sharing information or paying fees."
        )

    if "account_threat" in rule_names:

        recommendations.append(
            "Contact the organization using its "
            "official app or known contact number."
        )

    url_result = result.get("url_analysis", {})

    url_items = url_result.get("results", [])

    for item in url_items:

        score = item.get("url_risk_score")

        if (
            item.get("prediction") == 1
            or (score is not None and score >= 30)
        ):

            recommendations.append(
                "Avoid opening suspicious links. "
                "Access the official website directly."
            )

            break

    if url_result.get("status") == "partial_or_invalid":

        recommendations.append(
            "Some URLs could not be analyzed. "
            "Do not assume they are safe."
        )

    if risk_level in (
        "HIGH RISK", "CRITICAL RISK"
    ):

        recommendations.append(
            "Do not act on the message until "
            "its authenticity is independently verified."
        )

    elif risk_level == "SUSPICIOUS":

        recommendations.append(
            "Verify the sender before responding."
        )

    elif risk_level == "LOW DETECTED RISK":

        recommendations.append(
            "Few risk indicators were detected, "
            "but this does not guarantee safety."
        )

    else:

        recommendations.append(
            "Insufficient evidence. "
            "Provide more context for analysis."
        )

    return list(dict.fromkeys(recommendations))


# Generate human-readable summary

def generate_summary(result):

    score = result.get("final_risk_score")

    level = result.get(
        "risk_level", "INSUFFICIENT EVIDENCE"
    )

    if score is None:

        return (
            "The system could not calculate a "
            "reliable heuristic score from the "
            "available input."
        )

    return (
        f"The system assigned a heuristic risk "
        f"score of {score:.2f}/100. "
        f"Classification: {level}. "
        f"This is not a verified fraud probability."
    )


# Main Explainable AI function

def explain_risk(result):

    if not isinstance(result, dict):

        raise TypeError(
            "Risk analysis result must be a dictionary"
        )

    report = {

        "project": "AI Scam Detector",

        "xai_version": "1.0",

        "status":
            result.get("status", "unavailable"),

        "risk_level":
            result.get("risk_level"),

        "base_risk_score":
            result.get("base_risk_score"),

        "final_risk_score":
            result.get("final_risk_score"),

        "summary":
            generate_summary(result),

        "component_contributions":
            explain_components(result),

        "text_explanation":
            explain_text(result),

        "url_explanations":
            explain_urls(result),

        "rule_explanations":
            explain_rules(result),

        "priority_adjustments":
            result.get("priority_adjustments", []),

        "negated_requests_removed":
            result.get("negated_requests_removed", 0),

        "safety_recommendations":
            generate_recommendations(result),

        "limitations":
            result.get("limitations", [
                "Insufficient input for analysis."
            ]),

        "calibrated_probability": False,

        "safety_verified": False,

        "website_visited": False,

        "automatic_blocking": False

    }

    return report


# Interactive XAI testing

if __name__ == "__main__":

    print("\n===== EXPLAINABLE AI ENGINE =====")

    print("Version: 1.0")

    print("Mode: Research Prototype")

    print("Type 'exit' to stop.")

    while True:

        text = input("\nEnter Message or URL: ")

        if text.strip().lower() == "exit":

            print("\nXAI Engine Stopped.")

            break

        try:

            risk_result = analyze_risk(text)

            report = explain_risk(risk_result)

            print("\n===== EXPLAINABLE AI REPORT =====")

            print(
                json.dumps(
                    report,
                    indent=4,
                    ensure_ascii=False
                )
            )

        except Exception as error:

            print("Analysis Error:", error)
