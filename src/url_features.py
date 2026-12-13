
import re
import math
import ipaddress
import pandas as pd
import tldextract
from pathlib import Path
from collections import Counter
from urllib.parse import urlparse

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "phishing"

INPUT_PATH = DATA_DIR / "phishing_urls.csv"
OUTPUT_PATH = DATA_DIR / "url_features.csv"

# Offline domain extraction
extract_domain = tldextract.TLDExtract(
    suffix_list_urls=()
)

SUSPICIOUS_KEYWORDS = [
    "login", "verify", "update", "password",
    "secure", "account", "banking", "otp",
    "kyc", "reward", "free", "prize",
    "urgent", "claim", "wallet", "refund"
]

SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co",
    "is.gd", "cutt.ly", "rb.gy", "shorturl.at"
}

# Calculate URL entropy
def calculate_entropy(text):
    if not text:
        return 0.0

    counts = Counter(text)

    return -sum(
        (count / len(text)) *
        math.log2(count / len(text))
        for count in counts.values()
    )

# Extract numerical features
def extract_features(url):
    url = str(url).strip()

    has_scheme = bool(
        re.match(r"^https?://", url, re.I)
    )

    normalized_url = (
        url if has_scheme else "https://" + url
    )

    try:
        parsed = urlparse(normalized_url)
        hostname = parsed.hostname or ""

        if not hostname:
            return None

    except ValueError:
        return None

    domain = extract_domain(hostname)

    registered_domain = (
        f"{domain.domain}.{domain.suffix}"
        if domain.suffix else domain.domain
    )

    # IP address detection
    try:
        ipaddress.ip_address(hostname)
        has_ip = 1
    except ValueError:
        has_ip = 0

    lower_url = url.lower()

    features = {
        "url_length": len(url),
        "hostname_length": len(hostname),
        "domain_length": len(registered_domain),
        "path_length": len(parsed.path),
        "query_length": len(parsed.query),

        "has_https": int(
            lower_url.startswith("https://")
        ),

        "has_ip": has_ip,

        "subdomain_count": len(
            domain.subdomain.split(".")
        ) if domain.subdomain else 0,

        "dot_count": url.count("."),
        "hyphen_count": url.count("-"),
        "underscore_count": url.count("_"),
        "slash_count": url.count("/"),
        "question_count": url.count("?"),
        "equal_count": url.count("="),
        "at_count": url.count("@"),
        "percent_count": url.count("%"),
        "ampersand_count": url.count("&"),

        "digit_count": sum(
            char.isdigit() for char in url
        ),

        "letter_count": sum(
            char.isalpha() for char in url
        ),

        "special_char_count": sum(
            not char.isalnum() for char in url
        ),

        "suspicious_keyword_count": sum(
            word in lower_url
            for word in SUSPICIOUS_KEYWORDS
        ),

        "is_shortened": int(
            registered_domain.lower() in SHORTENERS
        ),

        "has_punycode": int(
            "xn--" in hostname.lower()
        ),

        "has_credentials": int(
            parsed.username is not None
        ),

        "url_entropy": calculate_entropy(url)
    }

    return features

# Main feature extraction process
def main():

    print("\n===== URL FEATURE EXTRACTION STARTED =====")

    df = pd.read_csv(INPUT_PATH)

    print("Dataset loaded successfully.")
    print("Total URLs:", len(df))

    records = []
    skipped = 0

    for index, row in enumerate(
        df.itertuples(index=False), start=1
    ):

        features = extract_features(row.url)

        if features is None:
            skipped += 1
            continue

        features["url"] = row.url
        features["target"] = int(row.target)

        records.append(features)

        if index % 10000 == 0:
            percentage = index / len(df) * 100

            print(
                f"Processed: {index}/{len(df)} "
                f"({percentage:.2f}%)"
            )

    features_df = pd.DataFrame(records)

    features_df.to_csv(
        OUTPUT_PATH,
        index=False
    )

    print("\n===== FEATURE EXTRACTION RESULTS =====")

    print("Total processed URLs:", len(features_df))
    print("Skipped URLs:", skipped)
    print("Total numerical features:",
          len(features_df.columns) - 2)

    print("\nClass distribution:")
    print(features_df["target"].value_counts())

    print("\nMissing values:",
          features_df.isnull().sum().sum())

    print("\nFeature dataset saved successfully.")
    print("Saved location:", OUTPUT_PATH)

    print("\n===== FEATURE EXTRACTION COMPLETED =====")


if __name__ == "__main__":
    main()
