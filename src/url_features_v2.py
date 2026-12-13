
import pandas as pd
import numpy as np
import joblib
import json
import time

from pathlib import Path
from url_features import extract_features

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data/phishing_v2/processed"
REPORT_DIR = BASE_DIR / "reports/url_v2"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Load original feature configuration

v1_model = joblib.load(
    BASE_DIR / "models/phishing_url_model.pkl"
)

FEATURE_NAMES = list(v1_model["feature_names"])

assert len(FEATURE_NAMES) == 25

print("\n===== V2 FEATURE ENGINEERING =====")
print("Numerical Features:", len(FEATURE_NAMES))


def process_dataset(input_name, output_name):

    start_time = time.time()

    df = pd.read_csv(DATA_DIR / input_name)

    records = []
    rejected = 0

    total = len(df)

    print("\nProcessing:", input_name)
    print("Total URLs:", total)

    for index, row in enumerate(
        df.itertuples(index=False),
        start=1
    ):

        features = extract_features(row.url)

        if features is None:
            rejected += 1
            continue

        assert set(features) == set(FEATURE_NAMES)

        record = {
            "url": row.url,
            "domain": row.domain,
            "source": row.source,
            "label_status": row.label_status,
            "target": int(row.target)
        }

        record.update({
            name: features[name]
            for name in FEATURE_NAMES
        })

        records.append(record)

        if index % 10000 == 0 or index == total:

            print(
                f"Processed: {index}/{total} "
                f"({index / total * 100:.2f}%)"
            )

    result = pd.DataFrame(records)

    assert not result.empty
    assert result["url"].is_unique
    assert set(result["target"]) == {0, 1}

    numeric = result[FEATURE_NAMES]

    assert not numeric.isna().any().any()
    assert np.isfinite(
        numeric.to_numpy(dtype=float)
    ).all()

    output = DATA_DIR / output_name

    result.to_csv(output, index=False)

    summary = {
        "input_samples": total,
        "processed_samples": len(result),
        "rejected_samples": rejected,
        "numerical_features": len(FEATURE_NAMES),
        "missing_values": int(
            result.isna().sum().sum()
        ),
        "legitimate_samples": int(
            (result["target"] == 0).sum()
        ),
        "phishing_samples": int(
            (result["target"] == 1).sum()
        ),
        "unique_domains": int(
            result["domain"].nunique()
        ),
        "processing_time_seconds": round(
            time.time() - start_time, 2
        )
    }

    print("\nDataset saved:", output)
    print(json.dumps(summary, indent=4))

    return result, summary


# Process training dataset

train, train_summary = process_dataset(
    "url_train_v2.csv",
    "url_train_features_v2.csv"
)

# Process validation dataset

validation, val_summary = process_dataset(
    "url_validation_v2.csv",
    "url_validation_features_v2.csv"
)


# Verify domain separation

domain_overlap = (
    set(train["domain"])
    & set(validation["domain"])
)

assert not domain_overlap

# Generate final report

summary = {
    "feature_count": len(FEATURE_NAMES),
    "feature_names": FEATURE_NAMES,
    "training": train_summary,
    "validation": val_summary,
    "train_validation_domain_overlap": len(
        domain_overlap
    ),
    "feature_compatibility_with_v1": True
}

report = REPORT_DIR / "feature_engineering_v2.json"

report.write_text(
    json.dumps(summary, indent=4)
)

print("\n===== FINAL FEATURE ENGINEERING SUMMARY =====")

print(json.dumps(summary, indent=4))

print("\nReport Saved:", report)

print("\n===== FEATURE ENGINEERING COMPLETED =====")
