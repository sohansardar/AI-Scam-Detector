# Scam Detection Workflow

## Detection Pipeline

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

## Risk Classification

| Final Risk Score | Classification |
|---|---|
| 0 to below 30 | LOW DETECTED RISK |
| 30 to below 60 | SUSPICIOUS |
| 60 to below 80 | HIGH RISK |
| 80 to 100 | CRITICAL RISK |

INSUFFICIENT EVIDENCE is returned when adequate
scoring evidence is unavailable.

## Weighted Risk Calculation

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

## Safety Constraints

- No automatic website blocking.
- No submitted website visiting.
- No guaranteed safety declarations.
- No production readiness claims.
