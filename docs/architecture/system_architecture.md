# AI Scam Detector - System Architecture

## 1. Architecture Overview

The application follows a modular architecture
that integrates text classification, offline URL
analysis, rule-based detection, combined risk
assessment and explainable AI.

## 2. System Architecture Diagram

```mermaid
flowchart TD
    A[User Input] --> B[Streamlit Interface]
    B --> C[Privacy Consent]
    C --> D[Input Validation]
    D --> E[Input Processing]
    E --> F[Text Analysis]
    E --> G[URL Analysis]
    E --> H[Rule Engine]
    F --> I[Combined Risk Engine]
    G --> I
    H --> I
    I --> J[Explainable AI]
    J --> K[Privacy Protection]
    K --> L[Risk Assessment Display]
    K --> M[Session History]
    M --> N[Secure Report Export]
```

## 3. Presentation Layer

The Streamlit application provides six pages:

- Dashboard
- Scam Scanner
- Analysis History
- Model Performance
- Privacy and Safety
- About

## 4. Text Analysis Layer

The selected text classification model uses
TF-IDF feature extraction and Linear SVM.

The model was trained on spam and ham labels.
Its output is used as a heuristic indicator,
not a calibrated fraud probability.

The LSTM model is an experimental alternative
and is not the active text classifier.

## 5. URL Analysis Layer

The active URL model is Random Forest V2.

It uses 25 structural URL features and
additional heuristic indicators.

URL analysis is performed offline without
visiting the submitted website.

The model has known false-positive limitations.

## 6. Rule-Based Detection Layer

The rule engine investigates indicators such as:

- Urgency
- Financial requests
- Credential requests
- OTP requests
- Prize and reward claims
- Account threats
- Job registration payments
- Impersonation indicators
- Suspicious links

## 7. Combined Risk Engine

Configured base weights:

| Component | Weight |
|---|---:|
| Text analysis | 30% |
| URL analysis | 40% |
| Rule engine | 30% |

Weights are normalized across available components.

Priority adjustments may increase the final score
when specific high-risk indicators are detected.

A separate elevated URL warning may be displayed
independently of the combined risk level.

## 8. Explainable AI Layer

The explanation module provides:

- Component contributions
- Text classification explanations
- URL structural indicators
- Rule-based indicators
- Priority adjustments
- Safety recommendations
- System limitations

## 9. Privacy Layer

The application implements consent verification,
sensitive information masking and session-based
metadata history.

Report exports are restricted to approved metadata.

These protections do not guarantee complete
sensitive information detection or secure erasure.

## 10. Core Modules

| Module | Responsibility |
|---|---|
| app/main.py | Streamlit application |
| src/scam_detector.py | Detection interface |
| src/text_analyzer.py | Text classification |
| src/url_analyzer.py | URL risk assessment |
| src/rule_engine.py | Rule-based detection |
| src/risk_engine.py | Combined risk scoring |
| src/explainable_ai.py | Risk explanations |
| app/utils/backend.py | Application integration |
| app/utils/history_manager.py | Session history |
| app/utils/display_privacy.py | Result protection |
| app/utils/secure_export.py | Metadata export |

## 11. Deployment Architecture

The current implementation is a locally tested
academic research prototype.

Public hosting requires dependency compatibility,
licensing, privacy and security review.
