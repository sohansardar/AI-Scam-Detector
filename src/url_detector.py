
import re
import ipaddress
import tldextract
import validators

from urllib.parse import urlparse

# Offline domain extraction
extract_domain = tldextract.TLDExtract(
    suffix_list_urls=()
)

# Suspicious keywords
SUSPICIOUS_KEYWORDS = [
    "login",
    "verify",
    "update",
    "password",
    "secure",
    "account",
    "banking",
    "otp",
    "kyc",
    "reward",
    "free",
    "prize",
    "urgent",
    "claim",
    "wallet",
    "refund"
]

# URL shortening services
SHORTENERS = {
    "bit.ly",
    "tinyurl.com",
    "t.co",
    "is.gd",
    "cutt.ly",
    "rb.gy",
    "shorturl.at"
}


def extract_urls(text):

    pattern = r'(?:https?://|www\.)[^\s<>"\']+'

    urls = re.findall(
        pattern,
        text,
        flags=re.IGNORECASE
    )

    return [
        url.rstrip(".,;!?)]}")
        for url in urls
    ]


def analyze_url(url):

    url = url.strip()

    if not re.match(r"^https?://", url, re.I):
        url = "https://" + url

    try:
        parsed = urlparse(url)
        hostname = parsed.hostname or ""
    except ValueError:
        return {
            "url": url,
            "status": "Invalid URL"
        }

    if not validators.url(url):
        return {
            "url": url,
            "status": "Invalid URL"
        }

    domain = extract_domain(hostname)

    registered_domain = (
        f"{domain.domain}.{domain.suffix}"
        if domain.suffix
        else domain.domain
    )

    risk_score = 0
    reasons = []

    # Check URL length
    if len(url) > 75:
        risk_score += 10
        reasons.append("Unusually long URL")

    # Check HTTPS
    if parsed.scheme.lower() != "https":
        risk_score += 10
        reasons.append("HTTPS not used")

    # Check IP address
    try:
        ipaddress.ip_address(hostname)

        risk_score += 25
        reasons.append("IP address used as hostname")

    except ValueError:
        pass

    # Check suspicious keywords
    found_keywords = [
        word for word in SUSPICIOUS_KEYWORDS
        if word in url.lower()
    ]

    if found_keywords:
        risk_score += min(
            len(found_keywords) * 5, 25
        )

        reasons.append(
            "Suspicious keywords: "
            + ", ".join(found_keywords)
        )

    # Check excessive subdomains
    if domain.subdomain.count(".") >= 2:
        risk_score += 15
        reasons.append("Multiple subdomains")

    # Check URL shorteners
    if registered_domain.lower() in SHORTENERS:
        risk_score += 20
        reasons.append("Shortened URL")

    # Check embedded credentials
    if parsed.username is not None:
        risk_score += 20
        reasons.append("Embedded URL credentials")

    # Check hyphens
    if hostname.count("-") >= 3:
        risk_score += 10
        reasons.append("Multiple hyphens in hostname")

    # Check Punycode
    if "xn--" in hostname.lower():
        risk_score += 15
        reasons.append("Punycode domain detected")

    # Check URL encoding
    if url.count("%") >= 3:
        risk_score += 10
        reasons.append("Multiple encoded characters")

    # Limit score
    risk_score = min(risk_score, 100)

    # Risk classification
    if risk_score >= 60:
        status = "HIGH RISK"

    elif risk_score >= 30:
        status = "SUSPICIOUS"

    else:
        status = "LOW DETECTED RISK"

    return {
        "url": url,
        "domain": registered_domain,
        "risk_score": risk_score,
        "status": status,
        "reasons": reasons
    }


def display_result(result):

    print("\n===== URL ANALYSIS RESULT =====")

    print("URL:", result["url"])
    print("Status:", result["status"])

    if "risk_score" not in result:
        return

    print("Domain:", result["domain"])
    print("Risk Score:", result["risk_score"], "/ 100")

    print("\nDetected Indicators:")

    if result["reasons"]:

        for reason in result["reasons"]:
            print("-", reason)

    else:
        print("No structural warning signs detected.")

    print("\nNote: This is a heuristic risk score.")
    print("It does not guarantee website safety.")


# Main application
if __name__ == "__main__":

    print("\n===== AI SCAM DETECTOR =====")
    print("URL & PHISHING ANALYSIS MODULE")
    print("Type 'exit' to stop.")

    while True:

        user_input = input(
            "\nEnter URL or message: "
        ).strip()

        if user_input.lower() == "exit":
            print("URL Detector stopped.")
            break

        if not user_input:
            print("Please enter a URL or message.")
            continue

        urls = extract_urls(user_input)

        if not urls and " " not in user_input:
            urls = [user_input]

        if not urls:
            print("No URL detected.")
            continue

        for url in urls:

            result = analyze_url(url)

            display_result(result)
