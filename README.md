# AI Scam Detector

### Intelligent Fraud Risk Detection System

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Machine Learning](https://img.shields.io/badge/Machine-Learning-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Research_Prototype-orange)

## Project Overview

AI Scam Detector is an academic research prototype
designed to identify potential scam indicators in
digital messages and suspicious URLs using machine
learning, natural language processing, rule-based
analysis and explainable AI.

This repository contains source code and
technical documentation only.

Trained models and datasets are not distributed.

## Project Objectives

- Identify suspicious message patterns.
- Analyze structural URL risk indicators.
- Combine machine learning and rule-based scores.
- Provide interpretable risk explanations.
- Demonstrate privacy-aware application design.
- Evaluate existing models using documented benchmarks.

## Key Features

The original local application implements:

- SMS and email analysis
- WhatsApp message analysis
- Job offer scam analysis
- Offline URL risk analysis
- Combined risk scoring
- Independent URL warnings
- Explainable AI
- Interactive Streamlit dashboard
- Session-based analysis history
- Metadata-only report export
- Consent and privacy controls

## System Architecture

```mermaid
flowchart TD
    A[User Input] --> B[Input Validation]
    B --> C[Text Analysis]
    B --> D[Offline URL Analysis]
    B --> E[Rule-Based Analysis]
    C --> F[Combined Risk Engine]
    D --> F
    E --> F
    D --> H[Independent URL Warning]
    F --> G[Explainable AI]
    G --> I[Privacy-Aware Result Display]
    H --> I
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core development |
| scikit-learn | Machine learning |
| PyTorch | Experimental deep learning |
| TF-IDF | Text feature extraction |
| Linear SVM | SMS spam classification |
| Random Forest | URL risk classification |
| pandas and NumPy | Data processing |
| Streamlit | Web application |
| Plotly | Interactive visualization |

## Existing Benchmark Results

| Model | Evaluation Scope | Accuracy | F1 Score |
|---|---|---:|---:|
| Linear SVM | SMS held-out test | 98.45% | 93.75% |
| LSTM | SMS held-out test | 96.90% | 87.69% |
| URL Random Forest V2 | Provisional URL benchmark | 65.07% | 48.48% |
| Combined Risk Engine | Synthetic benchmark | 82.00% | 80.43% |

These results were obtained on different benchmarks
and should not be interpreted as directly comparable
model rankings.

The URL benchmark was used for model selection.
Its labels were not independently verified.

The synthetic risk benchmark does not establish
real-world fraud detection accuracy.

## Combined Risk Classification

| Risk Score | Classification |
|---|---|
| 0 to below 30 | Low Detected Risk |
| 30 to below 60 | Suspicious |
| 60 to below 80 | High Risk |
| 80 to 100 | Critical Risk |

Insufficient evidence is reported separately.

Risk scores are heuristic indicators,
not calibrated fraud probabilities.

Independent URL warnings may be elevated even
when the final combined risk score is lower.

## Application Availability

This is a code and documentation release.

The full local application requires trained model
artifacts that are intentionally excluded from
this repository.

Cloning this repository alone will not provide
a fully functional AI scanner.

No public live scanner is currently provided.

## Privacy and Safety

The original local application is designed to:

- Request consent before scanner analysis.
- Mask recognized sensitive information.
- Avoid visiting suspicious websites.
- Avoid automatic website blocking.
- Maintain session-based metadata history.

Pattern-based masking cannot guarantee detection
of every sensitive value.

The project has not received a production
security or privacy certification.

## Known Limitations

- SMS spam classification is not equivalent
  to fraud detection.
- URL V2 has a substantial false-positive rate.
- Combined risk benchmark recall is 74%.
- Risk scores are not calibrated probabilities.
- Real-world detection accuracy is not established.
- The system primarily targets English messages.
- The project is not production-ready.

## Documentation

- [Model Card](MODEL_CARD.md)
- [Third-Party Notices](THIRD_PARTY_NOTICES.md)
- [Public Release Policy](RELEASE_POLICY.md)
- [MIT License](LICENSE)

## Future Scope

- Independently verified evaluation datasets
- Improved URL model generalization
- Multilingual scam detection
- Probability calibration
- Stronger privacy and security validation
- Approved public application deployment

## Developer

**Sohan Sardar**

Electronics Engineering - VLSI

Interests: Artificial Intelligence, Machine Learning,
Electronics and Intelligent Systems.

## License

Original project code and documentation are
released under the MIT License where the author
has the necessary rights.

Third-party materials retain their respective licenses.

See THIRD_PARTY_NOTICES.md for attribution details.

## Disclaimer

This project is intended for academic research
and educational purposes.

Do not rely on its outputs as definitive proof
that a message or website is safe or fraudulent.
