# AI Scam Detector - Dataset Documentation

## 1. SMS Spam Collection Dataset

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

## 2. Text Data Preprocessing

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

## 3. PhiUSIIL Phishing URL Dataset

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

## 4. URL Model V2 Dataset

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

## 5. Provisional URL Evaluation Benchmark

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

## 6. Integrated Risk Evaluation Dataset

Total synthetic scenarios: 100

- Legitimate scenarios: 50
- Scam scenarios: 50
- Scenario categories: 10
- Scenarios containing URLs: 19

The scenarios were authored for functional
and benchmark evaluation.

They are not independently verified real-world
fraud incidents.

## 7. Dataset File Locations

- data/cleaned_dataset.csv
- data/phishing/PhiUSIIL_Phishing_URL_Dataset.csv
- data/phishing_v2/processed/url_train_v2.csv
- data/phishing_v2/processed/url_validation_v2.csv
- data/phishing_v2/independent_test/processed/independent_test_dataset.csv
- data/risk_testing/risk_evaluation_dataset.csv

## 8. Dataset Quality and Limitations

Existing quality checks covered missing values,
duplicate rows, label distributions and selected
URL overlap measurements.

No fresh independent final evaluation dataset
was collected under the revised testing plan.

Dataset provenance, privacy and redistribution
permissions must be reviewed before publication.

Raw datasets and provisional data must not be
automatically included in the public repository.
