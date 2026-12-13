# AI Scam Detector
## Application User Guide

Developer: Sohan Sardar
Project Type: Academic Research Prototype

## 1. Introduction

AI Scam Detector is a browser-based application
that analyzes suspicious messages and URLs using
machine learning, rule-based detection and
explainable AI.

The application provides preliminary risk
assessment rather than guaranteed fraud detection.

## 2. System Requirements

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

## 3. Application Launch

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

## 4. Application Navigation

### Dashboard

Displays the project overview, system information
and application navigation.

### Scam Scanner

Analyzes textual messages and URLs.

### Analysis History

Displays session-based analysis metadata.

### Model Performance

Displays existing benchmark evaluation results.

### Privacy and Safety

Provides privacy information, consent controls
and responsible usage guidance.

### About

Provides project information and limitations.

## 5. Message Analysis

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

## 6. Example Messages

Normal message:

Your class starts tomorrow at 10 AM.

Suspicious message:

Your account will be blocked.
Share your OTP immediately.

Job payment message:

Pay a registration fee to confirm your job offer.

These examples are synthetic test messages.

## 7. URL Analysis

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

## 8. Risk Score Interpretation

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

## 9. Explainable AI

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

## 10. Analysis History

Open the Analysis History page to review
available session-based analysis metadata.

History is designed to exclude raw submitted
messages and sensitive personal information.

The application supports a maximum of 100
session history records.

History is not intended as permanent storage.

## 11. Report Export

Available report formats:

- CSV
- JSON
- PDF

Open Analysis History and select the available
export option after providing required consent.

Exported reports contain approved metadata.

Downloaded reports remain on the user's device
until the user removes them.

## 12. Clear Analysis History

Open the Analysis History page and select the
Clear History option.

This removes application session history.

It does not delete previously downloaded files
or guarantee secure memory erasure.

## 13. Privacy and Responsible Usage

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

## 14. Troubleshooting

### Application does not start

Confirm the project directory and virtual
environment are correct.

Check the installed dependencies:

```bash
python -m pip check
```

### Port 8502 is already in use

Check the existing local Streamlit process.

Alternatively, launch the application on another
available local port:

```bash
python -m streamlit run app/main.py --server.port 8503 --server.address 127.0.0.1 --browser.gatherUsageStats false
```

### Model loading error

Confirm that the required model artifacts exist.

Do not load model files from untrusted sources.

### Unexpected risk score

Distinguish the final combined risk score from
the URL-specific score.

Review the explanations and known limitations.

### Dependency compatibility warning

The existing V1 URL model has a scikit-learn
version compatibility warning.

Avoid arbitrary package upgrades or downgrades
without compatibility testing.

## 15. Stop the Application

Return to the Terminal running Streamlit.

Press Control + C to stop the local server.

## 16. Deployment Status

The application has been tested locally.

Public deployment requires additional licensing,
dependency compatibility, privacy and security
review.

Production readiness has not been established.
