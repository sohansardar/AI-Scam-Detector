# AI SCAM DETECTOR

## Intelligent Fraud Detection System

**FINAL TECHNICAL PROJECT REPORT**

**Prepared by:** Sohan Sardar

**Academic Domain:** Electronics Engineering - VLSI

**Project Domain:** Artificial Intelligence,
Machine Learning and Cybersecurity

**Project Type:** Academic Research Prototype

**Development Environment:** MacBook Air M4, macOS

**Report Date:** 14 December 2026

---

## Table of Contents

1. Abstract
2. Introduction and Project Objectives
3. System Architecture
4. Detection Methodology
5. Model Development Workflow
6. Dataset and Preprocessing
7. Machine Learning and Deep Learning
8. Performance Evaluation
9. Web Application and User Guide
10. Privacy Policy
11. Security Architecture
12. Project Limitations
13. Application Testing
14. Future Scope
15. Conclusion
16. References and Acknowledgments

---

## Chapter 1: Abstract

The increasing use of digital communication
platforms has created opportunities for phishing,
financial fraud, fake recruitment offers and
other forms of online scams.

This project presents an AI Scam Detector that
integrates machine learning, natural language
processing, URL feature analysis and rule-based
risk assessment within a browser-based application.

A TF-IDF-based Linear Support Vector Machine
is used for text spam classification, while a
Random Forest model analyzes structural URL
features. A Long Short-Term Memory network
is also investigated as an experimental
deep learning approach.

The system combines available model outputs
and rule-based indicators to generate risk
scores, risk levels, explanations and safety
recommendations.

The selected text classifier achieved 98.45%
accuracy and 93.75% F1-score on its existing
held-out spam classification dataset.

The provisional URL Model V2 achieved 65.07%
accuracy, 97.96% recall and 48.48% F1-score
on a previously used 292-sample URL benchmark.

The integrated risk engine achieved 82.00%
accuracy, 88.10% precision, 74.00% recall
and 80.43% F1-score on a 100-sample
synthetic benchmark.

The application is implemented using Streamlit
and includes message scanning, URL analysis,
explainable AI, session-based history and
privacy-conscious report export.

These results demonstrate the feasibility of
integrating multiple scam detection techniques.
However, false positives, provisional URL labels
and the absence of a fresh independent final
evaluation limit conclusions about real-world
performance.

The system is intended for academic research
and preliminary risk awareness rather than
production-level fraud prevention.

### Keywords

Artificial Intelligence, Scam Detection,
Phishing Detection, Machine Learning,
Natural Language Processing, TF-IDF,
Support Vector Machine, Random Forest,
Explainable AI, Cybersecurity, Streamlit.

---

## Chapter 2: Introduction and Project Objectives

### Intelligent Fraud Detection System

#### Developer
Sohan Sardar

#### Project Domain
Artificial Intelligence, Machine Learning,
Natural Language Processing and Cybersecurity

#### Project Type
Academic Research Prototype

### 1. Introduction

Digital communication platforms have become common
targets for fraudulent messages, phishing links,
financial scams and fake recruitment offers.

The AI Scam Detector is an intelligent software
application designed to identify potential scam
indicators in textual messages and URLs using
machine learning, natural language processing,
rule-based analysis and explainable AI.

### 2. Problem Statement

Traditional scam detection methods often depend
on manual verification and predefined rules.
These approaches may struggle to identify
changing scam patterns and misleading URLs.

This project investigates an integrated approach
that combines text classification, URL analysis
and rule-based risk assessment.

### 3. Project Objectives

- Identify suspicious textual messages.
- Analyze potential phishing URLs offline.
- Implement machine learning classification.
- Investigate deep learning-based text detection.
- Combine text, URL and rule-based risk scores.
- Provide explainable risk assessments.
- Develop an interactive web application.
- Implement session-based analysis history.
- Support privacy-conscious report generation.
- Evaluate performance using existing benchmarks.

### 4. Project Scope

The application supports:

- SMS analysis
- Email analysis
- WhatsApp message analysis
- Job offer analysis
- URL analysis
- General message analysis
- Explainable AI
- Risk assessment
- Analysis history
- CSV, JSON and PDF report export

### 5. Technology Stack

- Python
- Scikit-learn
- PyTorch
- NumPy
- Pandas
- SciPy
- Joblib
- Streamlit
- Plotly
- TF-IDF
- Linear Support Vector Machine
- Random Forest
- Long Short-Term Memory

### 6. Development Environment

Hardware: Apple MacBook Air M4
Operating System: macOS
Development Tool: Visual Studio Code
Programming Language: Python
Local Python Version: 3.14.7

### 7. Expected Benefits

- Faster preliminary scam assessment.
- Improved awareness of suspicious indicators.
- Transparent risk explanations.
- Accessible browser-based interface.
- Educational demonstration of AI in cybersecurity.

### 8. Project Limitations

The system is an academic research prototype.

It does not guarantee that a message or URL is safe.
Risk scores are not calibrated fraud probabilities.
URL analysis may produce substantial false positives.
Real-world generalization has not been established.
The system does not automatically block websites.
Production readiness has not been established.
Public deployment requires further review.

---

## Chapter 3: System Architecture

### 1. Architecture Overview

The application follows a modular architecture
that integrates text classification, offline URL
analysis, rule-based detection, combined risk
assessment and explainable AI.

### 2. System Architecture Diagram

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

### 3. Presentation Layer

The Streamlit application provides six pages:

- Dashboard
- Scam Scanner
- Analysis History
- Model Performance
- Privacy and Safety
- About

### 4. Text Analysis Layer

The selected text classification model uses
TF-IDF feature extraction and Linear SVM.

The model was trained on spam and ham labels.
Its output is used as a heuristic indicator,
not a calibrated fraud probability.

The LSTM model is an experimental alternative
and is not the active text classifier.

### 5. URL Analysis Layer

The active URL model is Random Forest V2.

It uses 25 structural URL features and
additional heuristic indicators.

URL analysis is performed offline without
visiting the submitted website.

The model has known false-positive limitations.

### 6. Rule-Based Detection Layer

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

### 7. Combined Risk Engine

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

### 8. Explainable AI Layer

The explanation module provides:

- Component contributions
- Text classification explanations
- URL structural indicators
- Rule-based indicators
- Priority adjustments
- Safety recommendations
- System limitations

### 9. Privacy Layer

The application implements consent verification,
sensitive information masking and session-based
metadata history.

Report exports are restricted to approved metadata.

These protections do not guarantee complete
sensitive information detection or secure erasure.

### 10. Core Modules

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

### 11. Deployment Architecture

The current implementation is a locally tested
academic research prototype.

Public hosting requires dependency compatibility,
licensing, privacy and security review.

---

## Chapter 4: Detection Methodology

### Detection Pipeline

```mermaid
flowchart TD
    A[Enter Message or URL] --> B{Consent Granted?}
    B -->|No| C[Request Consent]
    B -->|Yes| D{Valid Input?}
    D -->|No| E[Display Validation Error]
    D -->|Yes| F[Extract URLs and Process Text]
    F --> G[Text Model]
    F --> H[URL Model]
    F --> I[Rule Engine]
    G --> J[Normalize Available Weights]
    H --> J
    I --> J
    J --> K[Calculate Base Risk Score]
    K --> L[Apply Priority Adjustments]
    L --> M[Determine Final Risk Level]
    M --> N[Generate Explanations]
    N --> O[Protect Sensitive Information]
    O --> P[Display Analysis Results]
    P --> Q[Store Session Metadata]
```

### Risk Classification

| Final Risk Score | Classification |
|---|---|
| 0 to below 30 | LOW DETECTED RISK |
| 30 to below 60 | SUSPICIOUS |
| 60 to below 80 | HIGH RISK |
| 80 to 100 | CRITICAL RISK |

INSUFFICIENT EVIDENCE is returned when adequate
scoring evidence is unavailable.

### Weighted Risk Calculation

Base Risk Score:

R = sum(w_i * s_i) / sum(w_i)

Where:

- w_i = configured component weight
- s_i = available component risk score
- i = available scoring component

Unavailable components are excluded.

Priority adjustments may increase the final score.

The final risk score is bounded between 0 and 100.

Risk scores are heuristic assessments rather
than calibrated fraud probabilities.

### Safety Constraints

- No automatic website blocking.
- No submitted website visiting.
- No guaranteed safety declarations.
- No production readiness claims.

---

## Chapter 5: Model Development Workflow

```mermaid
flowchart TD
    A[Existing Datasets] --> B[Data Cleaning]
    B --> C[Dataset Splitting]
    C --> D[Text Feature Extraction]
    C --> E[URL Feature Extraction]
    D --> F[Naive Bayes]
    D --> G[Logistic Regression]
    D --> H[Linear SVM]
    C --> I[Experimental LSTM]
    E --> J[Random Forest V1 and V2]
    F --> K[Model Evaluation]
    G --> K
    H --> K
    I --> K
    J --> K
    K --> L[Model Selection]
    L --> M[Active Text and URL Models]
    M --> N[Risk Engine Integration]
    N --> O[Application Testing]
```

### Active Models

- Text: TF-IDF and Linear SVM
- URL: Random Forest V2

### Experimental Models

- Naive Bayes
- Logistic Regression
- LSTM
- Random Forest V1

### Evaluation Limitations

The URL benchmark was previously used for model
selection and is not a fresh blind final test.

The integrated risk benchmark contains synthetic
scenarios rather than independently verified
real-world fraud samples.

No additional model training was performed
during the revised final evaluation phase.

---

## Chapter 6: Dataset and Preprocessing

### 1. SMS Spam Collection Dataset

Source: UCI Machine Learning Repository

Original records: 5574
Cleaned records: 5158
Ham messages: 4516
Spam messages: 642

Target encoding:

- Ham: 0
- Spam: 1

The dataset contains spam and ham labels rather
than independently verified fraud labels.

### 2. Text Data Preprocessing

- Duplicate removal
- Missing-value verification
- Label encoding
- Stratified 80:20 dataset splitting
- Random seed: 42
- TF-IDF feature extraction
- Training-only vectorizer fitting

TF-IDF configuration:

- Maximum features: 10000
- N-gram range: 1 to 2
- Lowercase conversion
- Sublinear term frequency

### 3. PhiUSIIL Phishing URL Dataset

Source: UCI Machine Learning Repository

Original records: 235795
Unique URL records: 235370

Original class distribution:

- Legitimate: 134850
- Phishing: 100945

Original source labels:

- Legitimate: 1
- Phishing: 0

Internal model target encoding:

- Legitimate: 0
- Phishing: 1

### 4. URL Model V2 Dataset

Training records: 157765

- Legitimate target: 89526
- Phishing target: 68239

Validation records: 39525

- Legitimate target: 22187
- Phishing target: 17338

The V2 dataset includes additional provisional
legitimate URL candidates.

These candidate labels are not independently
verified ground truth.

URL feature extraction uses 25 structural
features without visiting submitted websites.

Domain-based grouping was used to reduce
cross-split domain overlap.

### 5. Provisional URL Evaluation Benchmark

Total records: 292

- Candidate legitimate URLs: 243
- Provider-labeled phishing URLs: 49

The benchmark was previously used for model
comparison and selection.

It must not be described as a fresh independent
final test.

Exact and normalized URL overlap checks were
performed against existing reference datasets.

Registered-domain overlap checks were also
performed using the existing parsing method.

These checks do not eliminate every possible
form of data leakage.

### 6. Integrated Risk Evaluation Dataset

Total synthetic scenarios: 100

- Legitimate scenarios: 50
- Scam scenarios: 50
- Scenario categories: 10
- Scenarios containing URLs: 19

The scenarios were authored for functional
and benchmark evaluation.

They are not independently verified real-world
fraud incidents.

### 7. Dataset File Locations

- data/cleaned_dataset.csv
- data/phishing/PhiUSIIL_Phishing_URL_Dataset.csv
- data/phishing_v2/processed/url_train_v2.csv
- data/phishing_v2/processed/url_validation_v2.csv
- data/phishing_v2/independent_test/processed/independent_test_dataset.csv
- data/risk_testing/risk_evaluation_dataset.csv

### 8. Dataset Quality and Limitations

Existing quality checks covered missing values,
duplicate rows, label distributions and selected
URL overlap measurements.

No fresh independent final evaluation dataset
was collected under the revised testing plan.

Dataset provenance, privacy and redistribution
permissions must be reviewed before publication.

Raw datasets and provisional data must not be
automatically included in the public repository.

---

## Chapter 7: Machine Learning and Deep Learning

### 1. Machine Learning Models

The following text classification algorithms
were investigated:

- Naive Bayes
- Logistic Regression
- Linear Support Vector Machine

Linear SVM was selected as the active text
classification model.

### 2. Active Text Classification Model

Algorithm: Linear Support Vector Machine
Feature extraction: TF-IDF
Maximum feature count: 10000

Model artifacts:

- models/best_model.pkl
- models/tfidf_vectorizer.pkl

Existing held-out spam classification results:

- Test samples: 1032
- Accuracy: 98.45%
- Precision: 93.75%
- Recall: 93.75%
- F1-score: 93.75%

Confusion matrix:

- True negatives: 896
- False positives: 8
- False negatives: 8
- True positives: 120

These metrics measure spam classification
performance, not general fraud detection.

### 3. Experimental Deep Learning Model

Algorithm: Long Short-Term Memory
Framework: PyTorch
Training epochs: 15
Selected epoch: 6

Existing test results:

- Accuracy: 96.90%
- F1-score: 87.69%

Model artifact:

- models/best_lstm_model.pth

The LSTM model is experimental and is not
the active application text classifier.

### 4. URL Detection Model V1

Algorithm: Random Forest
Number of estimators: 100
Maximum tree depth: 25
Class weighting: Balanced

Model artifact:

- models/phishing_url_model.pkl

The original held-out benchmark showed high
performance, but the model demonstrated severe
false-positive behavior on the provisional
292-sample URL benchmark.

V1 is not the active URL detection model.

### 5. Active URL Detection Model V2

Algorithm: Random Forest
Number of estimators: 100
Maximum tree depth: 25
Class weighting: Balanced
Structural features: 25
Classification threshold: 0.5

Model artifact:

- models/phishing_url_model_v2.pkl

Configuration:

- models/url_model_config.json

Existing validation results:

- Accuracy: 98.66%
- Precision: 97.65%
- Recall: 99.35%
- F1-score: 98.49%

Provisional 292-sample benchmark:

- Accuracy: 65.07%
- Precision: 32.21%
- Recall: 97.96%
- F1-score: 48.48%
- Balanced accuracy: 78.20%
- False-positive rate: 41.56%
- ROC-AUC: 90.92%

Confusion matrix:

- True negatives: 142
- False positives: 101
- False negatives: 1
- True positives: 48

V2 was provisionally selected because it
improved performance on this benchmark
relative to V1.

The benchmark was used for model selection
and does not establish independent final
generalization performance.

### 6. Combined Risk Engine

Configured component weights:

- Text model: 30%
- URL analysis: 40%
- Rule engine: 30%

Available weights are normalized before
calculating the base risk score.

Priority rules may increase the final score.

The system also supports separate elevated
URL warnings.

### 7. Model Runtime Environment

- Python: 3.14.7
- Scikit-learn: 1.9.1
- NumPy: 2.5.5
- Pandas: 3.1.2
- Joblib: 1.6.0
- PyTorch: 2.15.0

The existing V1 model produces a scikit-learn
version compatibility warning.

Local runtime tests passed for six classical
models. The experimental LSTM was not included
in that final runtime compatibility test.

### 8. Model Safety and Deployment

The models generate heuristic risk indicators.

Their scores are not calibrated probabilities
of fraud.

The application does not automatically block
websites or visit submitted URLs.

Model redistribution rights and cloud runtime
compatibility require review.

Production readiness has not been established.

---

## Chapter 8: Performance Evaluation

### 1. Evaluation Scope

Existing trained models and benchmarks were used.
No fresh independent final evaluation was performed.

### 2. Model Performance

| Model | Accuracy | F1-score |
|---|---:|---:|
| Linear SVM | 98.45% | 93.75% |
| LSTM | 96.90% | 87.69% |
| URL V1 Original | 99.70% | 99.57% |
| URL V2 Validation | 98.66% | 98.49% |
| URL V2 Provisional | 65.07% | 48.48% |
| Risk Engine | 82.00% | 80.43% |

These results represent different evaluation tasks
and datasets and must not be treated as a ranking.

### 3. URL Model Comparison

Previously used provisional benchmark: 292 samples.

| Metric | V1 | V2 |
|---|---:|---:|
| Accuracy | 16.78% | 65.07% |
| Precision | 16.78% | 32.21% |
| Recall | 100.00% | 97.96% |
| F1-score | 28.74% | 48.48% |
| False Positive Rate | 100.00% | 41.56% |

V2 reduced false positives relative to V1.
However, its false-positive rate remains substantial.
The benchmark was used for model selection.

### 4. Confusion Matrices

| Model | TN | FP | FN | TP |
|---|---:|---:|---:|---:|
| Linear SVM | 896 | 8 | 8 | 120 |
| URL Model V2 | 142 | 101 | 1 | 48 |
| Combined Risk Engine | 45 | 5 | 13 | 37 |

### 5. Integrated Risk Engine

Synthetic benchmark: 100 scenarios.

- Accuracy: 82.00%
- Precision: 88.10%
- Recall: 74.00%
- F1-score: 80.43%
- Specificity: 90.00%
- False-positive rate: 10.00%
- False-negative rate: 26.00%

### 6. Application Testing

- Manual functional checks: 62/62
- Backend smoke tests: 4/4
- Final automated checks: 46/46
- Total reported functional checks: 112/112

Functional checks are not classification accuracy
or independent security certification.

### 7. Evaluation Graphs

- **Model performance** (interactive graph available in the original local project; not included in this public release)
- **URL comparison** (interactive graph available in the original local project; not included in this public release)
- **Confusion matrix** (interactive graph available in the original local project; not included in this public release)
- **Risk performance** (interactive graph available in the original local project; not included in this public release)

### 8. Limitations

- Spam labels are not general fraud labels.
- URL labels include provisional candidates.
- URL over-detection remains unresolved.
- Synthetic scenarios do not establish real-world accuracy.
- No fresh independent final test was performed.
- Risk scores are not calibrated probabilities.
- Production readiness has not been established.

### 9. Conclusion

The results demonstrate the feasibility of integrating
text classification, URL analysis and rule-based scoring.
The system remains an academic research prototype.

---

## Chapter 9: Web Application and User Guide

### Application User Guide

Developer: Sohan Sardar
Project Type: Academic Research Prototype

### 1. Introduction

AI Scam Detector is a browser-based application
that analyzes suspicious messages and URLs using
machine learning, rule-based detection and
explainable AI.

The application provides preliminary risk
assessment rather than guaranteed fraud detection.

### 2. System Requirements

Locally tested environment:

- Apple MacBook Air M4
- macOS
- Python 3.14.7
- Existing Python virtual environment
- Streamlit
- Scikit-learn
- NumPy
- Pandas
- Joblib
- Plotly
- Tldextract
- Modern web browser
- Required trained model artifacts

Compatibility with other operating systems
and cloud environments requires verification.

### 3. Application Launch

Open Terminal and navigate to the project:

```bash
cd ~/AI_Scam_Detector
```

Activate the existing virtual environment:

```bash
source .venv/bin/activate
```

Launch the application:

```bash
python -m streamlit run app/main.py --server.port 8502 --server.address 127.0.0.1 --browser.gatherUsageStats false
```

Open the local application address:

http://127.0.0.1:8502

This address is accessible locally and is not
a public deployment URL.

### 4. Application Navigation

#### Dashboard

Displays the project overview, system information
and application navigation.

#### Scam Scanner

Analyzes textual messages and URLs.

#### Analysis History

Displays session-based analysis metadata.

#### Model Performance

Displays existing benchmark evaluation results.

#### Privacy and Safety

Provides privacy information, consent controls
and responsible usage guidance.

#### About

Provides project information and limitations.

### 5. Message Analysis

1. Open the Scam Scanner page.
2. Review the privacy information.
3. Provide consent before analysis.
4. Select the appropriate input type.
5. Enter a message without personal information.
6. Select the analysis control.
7. Review the final risk score and explanation.
8. Read the safety recommendations.

Supported input types:

- SMS
- Email
- WhatsApp
- Job Offer
- URL
- General Message

The input category provides context metadata.
All categories use the same integrated risk engine.

### 6. Example Messages

Normal message:

Your class starts tomorrow at 10 AM.

Suspicious message:

Your account will be blocked.
Share your OTP immediately.

Job payment message:

Pay a registration fee to confirm your job offer.

These examples are synthetic test messages.

### 7. URL Analysis

1. Open the Scam Scanner.
2. Select URL as the input type.
3. Paste the URL as plain text.
4. Start the analysis.
5. Review the structural indicators.
6. Review the URL-specific risk warning.

The application analyzes URL features offline.
It does not visit submitted websites or
automatically block them.

Do not open suspicious URLs to test their safety.

The active URL model has a substantial
false-positive limitation.

### 8. Risk Score Interpretation

| Score | Risk Level |
|---|---|
| 0 to below 30 | LOW DETECTED RISK |
| 30 to below 60 | SUSPICIOUS |
| 60 to below 80 | HIGH RISK |
| 80 to 100 | CRITICAL RISK |

INSUFFICIENT EVIDENCE may be displayed when
adequate scoring evidence is unavailable.

The final combined risk score and URL-specific
risk score are different measurements.

An elevated URL warning may be displayed even
when the combined risk level is lower.

Risk scores are not calibrated probabilities.

A low detected risk does not guarantee safety.

### 9. Explainable AI

The explanation section may display:

- Text classification indicators
- URL structural indicators
- Rule-based indicators
- Component contributions
- Priority adjustments
- Safety recommendations
- Model limitations

Explanations help users understand the system's
assessment but do not prove that fraud occurred.

### 10. Analysis History

Open the Analysis History page to review
available session-based analysis metadata.

History is designed to exclude raw submitted
messages and sensitive personal information.

The application supports a maximum of 100
session history records.

History is not intended as permanent storage.

### 11. Report Export

Available report formats:

- CSV
- JSON
- PDF

Open Analysis History and select the available
export option after providing required consent.

Exported reports contain approved metadata.

Downloaded reports remain on the user's device
until the user removes them.

### 12. Clear Analysis History

Open the Analysis History page and select the
Clear History option.

This removes application session history.

It does not delete previously downloaded files
or guarantee secure memory erasure.

### 13. Privacy and Responsible Usage

Do not submit:

- Real passwords
- Actual OTP codes
- Banking credentials
- Confidential documents
- Private financial information
- Unnecessary personal information

Sensitive information masking is not guaranteed
to identify every possible sensitive value.

Use synthetic or appropriately redacted messages.

### 14. Troubleshooting

#### Application does not start

Confirm the project directory and virtual
environment are correct.

Check the installed dependencies:

```bash
python -m pip check
```

#### Port 8502 is already in use

Check the existing local Streamlit process.

Alternatively, launch the application on another
available local port:

```bash
python -m streamlit run app/main.py --server.port 8503 --server.address 127.0.0.1 --browser.gatherUsageStats false
```

#### Model loading error

Confirm that the required model artifacts exist.

Do not load model files from untrusted sources.

#### Unexpected risk score

Distinguish the final combined risk score from
the URL-specific score.

Review the explanations and known limitations.

#### Dependency compatibility warning

The existing V1 URL model has a scikit-learn
version compatibility warning.

Avoid arbitrary package upgrades or downgrades
without compatibility testing.

### 15. Stop the Application

Return to the Terminal running Streamlit.

Press Control + C to stop the local server.

### 16. Deployment Status

The application has been tested locally.

Public deployment requires additional licensing,
dependency compatibility, privacy and security
review.

Production readiness has not been established.

---

## Chapter 10: Privacy Policy

### 1. Purpose

AI Scam Detector is an academic research
prototype for preliminary scam risk assessment.

This document describes the current local
application's intended privacy behavior.

It is not a legal compliance certification
or a finalized public hosting privacy policy.

### 2. User Consent

The Streamlit scanner requires user consent
before submitting input for analysis.

Consent controls are implemented at the
application interface and integration layer.

Direct backend and command-line access may
not enforce the same consent workflow.

### 3. Input Processing

Submitted messages and URLs are processed
by the application backend.

The local application is designed not to
persist raw submitted messages to disk
during normal analysis.

Users should avoid submitting confidential
or unnecessary personal information.

### 4. Sensitive Information Protection

The application uses pattern-based masking
and result filtering to reduce exposure of
sensitive information.

Protected information may include:

- Email addresses
- Phone numbers
- OTP values
- Credential-related information
- Financial identifiers

Pattern-based masking cannot guarantee
complete sensitive information detection.

### 5. Analysis History

Analysis history is session-based and limited
to a maximum of 100 metadata records.

Approved metadata fields include:

- Analysis identifier
- UTC timestamp
- Input type
- Analysis status
- Risk level
- Base risk score
- Final risk score
- Processing time

Raw messages are not intended to be stored
in the application history.

### 6. Report Export

The application supports consent-based
CSV, JSON and PDF metadata export.

Exported files remain under the user's
control after downloading.

Clearing application history does not
remove previously downloaded files.

### 7. Session Deletion

Users may clear their application history.

This operation does not guarantee secure
memory erasure or deletion of external logs.

### 8. Public Hosting

Public hosting has not yet been approved.

A hosted deployment requires additional
review of server-side processing, logs,
retention, access controls, hosting policies
and applicable privacy requirements.

Users must be informed of any material
changes in data processing behavior.

---

## Chapter 11: Security Architecture

### 1. Security Architecture

The application incorporates privacy consent,
input validation, result filtering, model
integrity verification and restricted exports.

These controls reduce selected risks but do
not establish comprehensive application security.

### 2. Input Validation

The backend validates submitted input type,
content and supported input categories.

The maximum supported input length is
20000 characters.

### 3. URL Safety

Submitted URLs are analyzed using structural
features and heuristic indicators.

The application is designed not to visit
submitted websites during analysis.

Automatic website blocking is disabled.

### 4. Model Integrity

The active URL model is verified against
its configured SHA-256 checksum.

Model artifacts must originate from trusted
sources.

Checksum verification alone does not prove
that a serialized model is safe or authentic.

Untrusted pickle and Joblib model files
must not be loaded.

### 5. Report Protection

The export workflow uses an approved
metadata field allowlist.

Sensitive analysis evidence is excluded
from normal metadata exports.

### 6. Local Server Configuration

The tested Streamlit application uses:

- Server address: 127.0.0.1
- Server port: 8502
- Streamlit usage statistics: Disabled

The loopback address limits direct network
access to the local machine.

It does not establish public hosting security.

### 7. Existing Functional Verification

Phase 11 privacy testing:

- Automated privacy checks: 360/360
- User-confirmed manual checks: 95/95

Phase 12 application testing:

- User-confirmed manual checks: 62/62
- Backend smoke tests: 4/4
- Final automated checks: 46/46
- Total reported functional checks: 112/112

These are functional verification results.
They are not independent penetration testing,
security certification or privacy compliance
certification.

### 8. Public Deployment Requirements

Before public deployment:

- Review dataset and model redistribution rights.
- Exclude private data and credentials.
- Review dependency compatibility.
- Review dependency security vulnerabilities.
- Review server logging and data retention.
- Review resource limits and abuse prevention.
- Verify public application privacy behavior.
- Clearly communicate research limitations.

Production readiness remains unestablished.

---

## Chapter 12: Project Limitations

### 1. Text Classification Limitations

The active Linear SVM model was trained
on spam and ham labels.

Spam classification performance must not
be interpreted as general fraud detection
accuracy.

### 2. URL Model Limitations

The active Random Forest V2 model achieved
the following results on a previously used
292-sample provisional benchmark:

- Accuracy: 65.07%
- Precision: 32.21%
- Recall: 97.96%
- F1-score: 48.48%
- False-positive rate: 41.56%

The benchmark includes provisional labels
and was used for model selection.

The system may flag ordinary HTTPS URLs
and legitimate-looking website paths.

### 3. Integrated Risk Engine Limitations

The combined risk engine was evaluated
using 100 synthetic scenarios.

- Accuracy: 82.00%
- Precision: 88.10%
- Recall: 74.00%
- F1-score: 80.43%
- False-negative rate: 26.00%

These results do not establish real-world
fraud detection accuracy.

### 4. Risk Score Limitations

Risk scores are heuristic measurements.

They are not calibrated fraud probabilities.

A low detected risk does not guarantee safety.
A high risk score does not prove fraud.

The final combined score and URL-specific
score are different measurements.

Browser score labeling requires further
review before public deployment.

### 5. Language Limitations

The existing text model and rule engine
primarily target English-language patterns.

Multilingual detection performance has
not been independently established.

### 6. Dataset Limitations

- Class imbalance exists in the text dataset.
- URL labels include provisional candidates.
- Synthetic scenarios have limited diversity.
- Semantic data leakage is not fully excluded.
- No fresh independent final test was performed.

### 7. Privacy Limitations

Pattern-based masking cannot identify
every form of sensitive information.

Session deletion does not guarantee secure
memory erasure.

Public hosting privacy behavior has not
yet been verified.

### 8. Runtime Limitations

The existing V1 URL model produces a
scikit-learn version compatibility warning.

Cloud runtime compatibility is unverified.

Long-term operation, concurrent usage
and production-scale load have not been
established.

### 9. Responsible Usage

Users should:

- Independently verify suspicious requests.
- Contact organizations through trusted channels.
- Avoid sharing passwords and actual OTP values.
- Avoid opening suspicious URLs.
- Treat AI results as preliminary indicators.

The application must not be the sole basis
for financial or security decisions.

### 10. Final Status

Academic Research Prototype: Yes
Local Functional Testing: Completed
Fresh Independent Final Evaluation: No
Calibrated Fraud Probability: No
Automatic Website Blocking: No
Production Ready: No
Public Deployment Approval: Pending

---

## Chapter 13: Application Testing

The final application verification included
manual testing, backend smoke testing and
automated consistency checks.

| Verification Type | Passed |
|---|---:|
| Manual functional checks | 62/62 |
| Backend smoke tests | 4/4 |
| Final automated checks | 46/46 |
| Total reported functional checks | 112/112 |
| Phase 12 completion checks | 14/14 |

The reported functional checks are not
independent classification accuracy tests
or comprehensive security certification.

No additional model retraining or new
evaluation data collection was performed
during the revised final evaluation.

---

## Chapter 14: Future Scope

- Improve URL model generalization.
- Reduce false-positive and false-negative rates.
- Collect independently verified benchmarks.
- Investigate multilingual scam detection.
- Improve risk score calibration.
- Expand privacy and security verification.
- Evaluate concurrent application usage.
- Establish compatible cloud deployment.

These are proposed future improvements.

---

## Chapter 15: Conclusion

The AI Scam Detector demonstrates the
integration of machine learning, natural
language processing, structural URL analysis,
rule-based risk assessment and explainable AI.

The selected text classifier achieved 98.45%
accuracy on its existing spam classification
test dataset.

The provisional URL V2 model achieved 65.07%
accuracy on a previously used 292-sample
benchmark, with substantial false positives.

The combined risk engine achieved 82.00%
accuracy on 100 synthetic scenarios.

The locally tested Streamlit application
provides an interactive interface for
preliminary scam risk awareness.

The project remains an academic research
prototype. Real-world generalization,
production readiness and public hosting
security have not been established.

---

## Chapter 16: References and Acknowledgments

Dataset and software resources:

1. UCI Machine Learning Repository - SMS Spam Collection.
2. UCI Machine Learning Repository - PhiUSIIL Phishing URL Dataset.
3. OpenPhish - Provider-labeled benchmark samples.
4. Scikit-learn documentation.
5. PyTorch documentation.
6. Streamlit documentation.
7. Plotly documentation.
8. Python documentation.

Third-party redistribution permissions
require verification before public release.

---

## Appendix A: Evaluation Graphs

- **Model Performance** (interactive graph available in the original local project; not included in this public release)
- **URL Model Comparison** (interactive graph available in the original local project; not included in this public release)
- **Risk Confusion Matrix** (interactive graph available in the original local project; not included in this public release)
- **Risk Engine Performance** (interactive graph available in the original local project; not included in this public release)

## Appendix B: Project Status

- Local application development: Completed.
- Existing benchmark evaluation: Completed with limitations.
- Production readiness: Not established.
- Public deployment approval: Pending.

**END OF TECHNICAL REPORT**
