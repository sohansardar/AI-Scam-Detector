# Model Development Workflow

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

## Active Models

- Text: TF-IDF and Linear SVM
- URL: Random Forest V2

## Experimental Models

- Naive Bayes
- Logistic Regression
- LSTM
- Random Forest V1

## Evaluation Limitations

The URL benchmark was previously used for model
selection and is not a fresh blind final test.

The integrated risk benchmark contains synthetic
scenarios rather than independently verified
real-world fraud samples.

No additional model training was performed
during the revised final evaluation phase.
