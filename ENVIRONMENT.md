# Python Environment Setup

## Reference Development Environment

| Component | Value |
|---|---|
| Python | 3.14.7 |
| Operating System | Darwin |
| Architecture | arm64 |
| Development Device | MacBook Air M4 |
| Environment Manager | Python venv |
| Dependency Configuration | requirements.txt |

## Release Scope

This repository contains source code and documentation
for an academic research prototype.

Trained model artifacts and datasets are intentionally
excluded from the public repository.

Installing dependencies alone will not enable the
complete AI scanner.

## Suggested Environment Setup

Use the reference Python version where available.

Create a virtual environment:

```bash
python3 -m venv .venv
```

Activate on macOS or Linux:

```bash
source .venv/bin/activate
```

Activate on Windows PowerShell:

```powershell
.venv/Scripts/Activate.ps1
```

Install the reference dependencies:

```bash
python -m pip install -r requirements.txt
```

Check installed dependency consistency:

```bash
python -m pip check
```

These are suggested setup commands.
A fresh installation has not yet been verified.

## Dependency Configuration

The requirements file contains pinned direct
dependencies identified through static source analysis.

It is not a complete transitive dependency lockfile.

Dynamic imports and optional development dependencies
may require additional configuration.

## Model Availability

The complete scanner requires compatible trained
models and supporting artifacts.

These files are not distributed with this release.

No public live scanner is provided.

## Compatibility Limitations

- The reference environment is macOS ARM64.
- Windows and Linux compatibility is unverified.
- Fresh environment installation is unverified.
- Cloud deployment compatibility is unverified.
- The application is not production-ready.

## Responsible Usage

Use this project for academic research and
educational purposes.

Risk scores are heuristic indicators, not
calibrated fraud probabilities.
