# AI Scam Detector - Performance Evaluation

## 1. Evaluation Scope

Existing trained models and benchmarks were used.
No fresh independent final evaluation was performed.

## 2. Model Performance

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

## 3. URL Model Comparison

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

## 4. Confusion Matrices

| Model | TN | FP | FN | TP |
|---|---:|---:|---:|---:|
| Linear SVM | 896 | 8 | 8 | 120 |
| URL Model V2 | 142 | 101 | 1 | 48 |
| Combined Risk Engine | 45 | 5 | 13 | 37 |

## 5. Integrated Risk Engine

Synthetic benchmark: 100 scenarios.

- Accuracy: 82.00%
- Precision: 88.10%
- Recall: 74.00%
- F1-score: 80.43%
- Specificity: 90.00%
- False-positive rate: 10.00%
- False-negative rate: 26.00%

## 6. Application Testing

- Manual functional checks: 62/62
- Backend smoke tests: 4/4
- Final automated checks: 46/46
- Total reported functional checks: 112/112

Functional checks are not classification accuracy
or independent security certification.

## 7. Evaluation Graphs

- **Model performance** (interactive graph available in the original local project; not included in this public release)
- **URL comparison** (interactive graph available in the original local project; not included in this public release)
- **Confusion matrix** (interactive graph available in the original local project; not included in this public release)
- **Risk performance** (interactive graph available in the original local project; not included in this public release)

## 8. Limitations

- Spam labels are not general fraud labels.
- URL labels include provisional candidates.
- URL over-detection remains unresolved.
- Synthetic scenarios do not establish real-world accuracy.
- No fresh independent final test was performed.
- Risk scores are not calibrated probabilities.
- Production readiness has not been established.

## 9. Conclusion

The results demonstrate the feasibility of integrating
text classification, URL analysis and rule-based scoring.
The system remains an academic research prototype.
