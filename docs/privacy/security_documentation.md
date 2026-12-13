# AI Scam Detector - Security Documentation

## 1. Security Architecture

The application incorporates privacy consent,
input validation, result filtering, model
integrity verification and restricted exports.

These controls reduce selected risks but do
not establish comprehensive application security.

## 2. Input Validation

The backend validates submitted input type,
content and supported input categories.

The maximum supported input length is
20000 characters.

## 3. URL Safety

Submitted URLs are analyzed using structural
features and heuristic indicators.

The application is designed not to visit
submitted websites during analysis.

Automatic website blocking is disabled.

## 4. Model Integrity

The active URL model is verified against
its configured SHA-256 checksum.

Model artifacts must originate from trusted
sources.

Checksum verification alone does not prove
that a serialized model is safe or authentic.

Untrusted pickle and Joblib model files
must not be loaded.

## 5. Report Protection

The export workflow uses an approved
metadata field allowlist.

Sensitive analysis evidence is excluded
from normal metadata exports.

## 6. Local Server Configuration

The tested Streamlit application uses:

- Server address: 127.0.0.1
- Server port: 8502
- Streamlit usage statistics: Disabled

The loopback address limits direct network
access to the local machine.

It does not establish public hosting security.

## 7. Existing Functional Verification

Phase 11 privacy testing:

- Automated privacy checks: 360/360
- User-confirmed manual checks: 95/95

Phase 12 application testing:

- User-confirmed manual checks: 62/62
- Backend smoke tests: 4/4
- Final automated checks: 46/46
- Total reported functional checks: 112/112

These are functional verification results.
They are not independent penetration testing,
security certification or privacy compliance
certification.

## 8. Public Deployment Requirements

Before public deployment:

- Review dataset and model redistribution rights.
- Exclude private data and credentials.
- Review dependency compatibility.
- Review dependency security vulnerabilities.
- Review server logging and data retention.
- Review resource limits and abuse prevention.
- Verify public application privacy behavior.
- Clearly communicate research limitations.

Production readiness remains unestablished.
