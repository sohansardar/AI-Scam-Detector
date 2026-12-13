
import json
import time

from datetime import datetime, timezone
from uuid import uuid4

from risk_engine import analyze_risk
from explainable_ai import explain_risk


PROJECT_NAME = "AI Scam Detector"
SYSTEM_VERSION = "1.0"

MAX_INPUT_LENGTH = 20000


# Supported input categories

INPUT_TYPES = {

    "1": "SMS",

    "2": "Email",

    "3": "WhatsApp",

    "4": "Job Offer",

    "5": "URL",

    "6": "General Message"

}


# Main unified application function

def detect_scam(text, input_type="General Message"):

    if not isinstance(text, str):

        raise TypeError(
            "Input must be a string"
        )

    if input_type not in INPUT_TYPES.values():

        raise ValueError(
            "Unsupported input category"
        )

    text = text.strip()

    if not text:

        raise ValueError(
            "Input cannot be empty"
        )

    if len(text) > MAX_INPUT_LENGTH:

        raise ValueError(
            "Input exceeds maximum allowed length"
        )

    start_time = time.perf_counter()

    # Generate combined risk analysis

    risk_result = analyze_risk(text)

    # Generate explainable AI report

    xai_report = explain_risk(risk_result)

    # Preserve strong URL warnings separately

    url_warnings = []

    for item in xai_report.get(
        "url_explanations", []
    ):

        score = item.get("combined_url_score")

        if score is not None and score >= 60:

            url_warnings.append({

                "domain": item.get("domain"),

                "url_risk_score": score,

                "warning": (
                    "Elevated URL risk indicator. "
                    "Do not ignore this warning "
                    "because of a lower combined score."
                )

            })

    processing_time = (
        time.perf_counter() - start_time
    )

    # Unified structured report

    report = {

        "project_name": PROJECT_NAME,

        "system_version": SYSTEM_VERSION,

        "analysis_id": str(uuid4()),

        "timestamp_utc": datetime.now(
            timezone.utc
        ).isoformat(),

        "input_type": input_type,

        "input_length": len(text),

        "status": xai_report["status"],

        "risk_level": xai_report["risk_level"],

        "base_risk_score":
            xai_report["base_risk_score"],

        "final_risk_score":
            xai_report["final_risk_score"],

        "summary": xai_report["summary"],

        "component_contributions":
            xai_report["component_contributions"],

        "text_explanation":
            xai_report["text_explanation"],

        "url_explanations":
            xai_report["url_explanations"],

        "url_warnings": url_warnings,

        "rule_explanations":
            xai_report["rule_explanations"],

        "priority_adjustments":
            xai_report["priority_adjustments"],

        "negated_requests_removed":
            xai_report["negated_requests_removed"],

        "safety_recommendations":
            xai_report["safety_recommendations"],

        "processing_time_seconds":
            round(processing_time, 4),

        "limitations":
            xai_report["limitations"],

        "deployment_mode": "research_prototype",

        "calibrated_probability": False,

        "safety_verified": False,

        "website_visited": False,

        "automatic_blocking": False,

        "input_saved_to_disk": False,

        "production_ready": False

    }

    return report


# Print application header

def print_header():

    print("\n" + "=" * 60)

    print("              AI SCAM DETECTOR")

    print("       Intelligent Fraud Detection System")

    print("                 Version 1.0")

    print("              Research Prototype")

    print("=" * 60)


# Print application menu

def print_menu():

    print("\n===== MAIN MENU =====")

    print("1. Analyze SMS")

    print("2. Analyze Email")

    print("3. Analyze WhatsApp Message")

    print("4. Analyze Job Offer")

    print("5. Analyze URL")

    print("6. Analyze General Message")

    print("7. System Information")

    print("0. Exit")


# Display human-readable report

def display_report(report):

    print("\n" + "=" * 60)

    print("              SCAM ANALYSIS REPORT")

    print("=" * 60)

    print("Input Type:", report["input_type"])

    print("Analysis ID:", report["analysis_id"])

    print("Status:", report["status"])

    score = report["final_risk_score"]

    if score is None:

        print("Final Risk Score: N/A")

    else:

        print(f"Final Risk Score: {score:.2f}/100")

    print("Risk Level:", report["risk_level"])

    print("\n----- COMPONENT CONTRIBUTIONS -----")

    for item in report["component_contributions"]:

        print(

            f"{item['component']}: "

            f"{item['risk_contribution']:.2f} points"

        )

    print("\n----- DETECTED WARNING SIGNS -----")

    rules = report["rule_explanations"]

    if rules:

        for index, item in enumerate(rules, 1):

            print(f"{index}. {item['reason']}")

            print(

                "   Evidence:",

                ", ".join(item["matched_evidence"])

            )

    else:

        print("No message rules matched.")


    print("\n----- URL ANALYSIS -----")

    if report["url_explanations"]:

        for item in report["url_explanations"]:

            print("Domain:", item.get("domain"))

            print(

                "Classification:",

                item.get("classification")

            )

            print(

                "URL Risk Score:",

                item.get("combined_url_score")

            )

            for reason in item.get(
                "warning_indicators", []
            ):

                print("-", reason)

    else:

        print("No URL analysis available.")


    if report["url_warnings"]:

        print("\n----- IMPORTANT URL WARNINGS -----")

        for item in report["url_warnings"]:

            print("Domain:", item["domain"])

            print(item["warning"])


    print("\n----- PRIORITY ADJUSTMENTS -----")

    if report["priority_adjustments"]:

        for item in report["priority_adjustments"]:

            print(item["reason"])

            print(

                f"{item['previous_score']} "

                f"-> {item['adjusted_score']}"

            )

    else:

        print("No priority adjustment applied.")


    print("\n----- SAFETY RECOMMENDATIONS -----")

    for index, item in enumerate(

        report["safety_recommendations"], 1

    ):

        print(f"{index}. {item}")


    print("\n----- MODEL LIMITATIONS -----")

    for item in report["limitations"]:

        print("-", item)


    print(

        "\nProcessing Time:",

        report["processing_time_seconds"],

        "seconds"

    )

    print("Website Visited: No")

    print("Safety Verified: No")

    print("Input Saved to Disk: No")

    print("=" * 60)


# Display system information

def show_system_information():

    print("\n===== SYSTEM INFORMATION =====")

    print("Project:", PROJECT_NAME)

    print("Version:", SYSTEM_VERSION)

    print("Text Model: Linear SVM")

    print("Text Features: TF-IDF")

    print("URL Model: Random Forest V2")

    print("URL Features: 25")

    print("Rule Engine: Regex Pattern Matching")

    print("Risk Engine: Weighted Heuristic Scoring")

    print("XAI Engine: Version 1.0")

    print("Mode: Research Prototype")

    print("Network Requests: Disabled")

    print("Automatic Blocking: Disabled")

    print("Automatic Report Saving: Disabled")

    print("Production Ready: No")


# Main application loop

def main():

    print_header()

    while True:

        print_menu()

        try:

            choice = input(
                "\nEnter your choice: "
            ).strip()

            if choice == "0":

                print("\nAI Scam Detector Stopped.")

                print("System Offline.")

                break

            if choice == "7":

                show_system_information()

                continue

            if choice not in INPUT_TYPES:

                print("Invalid choice. Try again.")

                continue

            input_type = INPUT_TYPES[choice]

            print(f"\nSelected Mode: {input_type}")

            print(
                "Enter input below. "
                "Type END on a separate line to finish."
            )

            lines = []

            while True:

                line = input()

                if line.strip() == "END":

                    break

                lines.append(line)

            text = "\n".join(lines)

            report = detect_scam(
                text, input_type
            )

            display_report(report)

            view_json = input(

                "\nView full JSON report? (y/n): "

            ).strip().lower()

            if view_json == "y":

                print(

                    json.dumps(

                        report,

                        indent=4,

                        ensure_ascii=False

                    )

                )

        except (KeyboardInterrupt, EOFError):

            print("\nSystem Stopped.")

            break

        except Exception as error:

            print("\nAnalysis Error:", error)


if __name__ == "__main__":

    main()
