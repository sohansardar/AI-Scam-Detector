# AI Scam Detector - Project Limitations

## 1. Text Classification Limitations

The active Linear SVM model was trained
on spam and ham labels.

Spam classification performance must not
be interpreted as general fraud detection
accuracy.

## 2. URL Model Limitations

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

## 3. Integrated Risk Engine Limitations

The combined risk engine was evaluated
using 100 synthetic scenarios.

- Accuracy: 82.00%
- Precision: 88.10%
- Recall: 74.00%
- F1-score: 80.43%
- False-negative rate: 26.00%

These results do not establish real-world
fraud detection accuracy.

## 4. Risk Score Limitations

Risk scores are heuristic measurements.

They are not calibrated fraud probabilities.

A low detected risk does not guarantee safety.
A high risk score does not prove fraud.

The final combined score and URL-specific
score are different measurements.

Browser score labeling requires further
review before public deployment.

## 5. Language Limitations

The existing text model and rule engine
primarily target English-language patterns.

Multilingual detection performance has
not been independently established.

## 6. Dataset Limitations

- Class imbalance exists in the text dataset.
- URL labels include provisional candidates.
- Synthetic scenarios have limited diversity.
- Semantic data leakage is not fully excluded.
- No fresh independent final test was performed.

## 7. Privacy Limitations

Pattern-based masking cannot identify
every form of sensitive information.

Session deletion does not guarantee secure
memory erasure.

Public hosting privacy behavior has not
yet been verified.

## 8. Runtime Limitations

The existing V1 URL model produces a
scikit-learn version compatibility warning.

Cloud runtime compatibility is unverified.

Long-term operation, concurrent usage
and production-scale load have not been
established.

## 9. Responsible Usage

Users should:

- Independently verify suspicious requests.
- Contact organizations through trusted channels.
- Avoid sharing passwords and actual OTP values.
- Avoid opening suspicious URLs.
- Treat AI results as preliminary indicators.

The application must not be the sole basis
for financial or security decisions.

## 10. Final Status

Academic Research Prototype: Yes
Local Functional Testing: Completed
Fresh Independent Final Evaluation: No
Calibrated Fraud Probability: No
Automatic Website Blocking: No
Production Ready: No
Public Deployment Approval: Pending
