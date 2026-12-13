# AI Scam Detector - Privacy Policy

## 1. Purpose

AI Scam Detector is an academic research
prototype for preliminary scam risk assessment.

This document describes the current local
application's intended privacy behavior.

It is not a legal compliance certification
or a finalized public hosting privacy policy.

## 2. User Consent

The Streamlit scanner requires user consent
before submitting input for analysis.

Consent controls are implemented at the
application interface and integration layer.

Direct backend and command-line access may
not enforce the same consent workflow.

## 3. Input Processing

Submitted messages and URLs are processed
by the application backend.

The local application is designed not to
persist raw submitted messages to disk
during normal analysis.

Users should avoid submitting confidential
or unnecessary personal information.

## 4. Sensitive Information Protection

The application uses pattern-based masking
and result filtering to reduce exposure of
sensitive information.

Protected information may include:

- Email addresses
- Phone numbers
- OTP values
- Credential-related information
- Financial identifiers

Pattern-based masking cannot guarantee
complete sensitive information detection.

## 5. Analysis History

Analysis history is session-based and limited
to a maximum of 100 metadata records.

Approved metadata fields include:

- Analysis identifier
- UTC timestamp
- Input type
- Analysis status
- Risk level
- Base risk score
- Final risk score
- Processing time

Raw messages are not intended to be stored
in the application history.

## 6. Report Export

The application supports consent-based
CSV, JSON and PDF metadata export.

Exported files remain under the user's
control after downloading.

Clearing application history does not
remove previously downloaded files.

## 7. Session Deletion

Users may clear their application history.

This operation does not guarantee secure
memory erasure or deletion of external logs.

## 8. Public Hosting

Public hosting has not yet been approved.

A hosted deployment requires additional
review of server-side processing, logs,
retention, access controls, hosting policies
and applicable privacy requirements.

Users must be informed of any material
changes in data processing behavior.
