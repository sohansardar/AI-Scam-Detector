# AI Scam Detector - Model Card

## Project Information

Developer: Sohan Sardar

Project Type: Academic Research Prototype

Domain: AI-Based Fraud Risk Detection

## Model Architecture

- TF-IDF and Linear SVM for SMS spam detection.
- Random Forest V2 for URL risk detection.
- Experimental LSTM model.
- Rule-based risk detection.
- Weighted risk aggregation.
- Explainable AI.

## Existing Benchmark Results

| Model | Benchmark | Accuracy | F1 |
|---|---|---:|---:|
| Linear SVM | SMS held-out test | 98.45% | 93.75% |
| LSTM | SMS held-out test | 96.90% | 87.69% |
| URL Model V2 | Provisional URL benchmark | 65.07% | 48.48% |
| Combined Risk Engine | Synthetic benchmark | 82.00% | 80.43% |

These results come from different benchmarks
and must not be directly compared as rankings.

## Known Limitations

- SMS spam detection is not equivalent to fraud detection.
- URL benchmark labels are not independently verified.
- The URL benchmark was used for model selection.
- URL V2 false-positive rate was approximately 41.56%.
- Synthetic risk benchmark recall was 74%.
- Risk scores are not calibrated probabilities.
- Real-world fraud detection accuracy is not established.
- No automatic website blocking.
- Not intended for production security decisions.

## Distribution Status

Trained model files are excluded from the
public code and documentation release.

The full AI scanner requires local model artifacts.

Public model redistribution is not approved.
