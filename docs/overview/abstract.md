# Abstract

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

## Keywords

Artificial Intelligence, Scam Detection,
Phishing Detection, Machine Learning,
Natural Language Processing, TF-IDF,
Support Vector Machine, Random Forest,
Explainable AI, Cybersecurity, Streamlit.
