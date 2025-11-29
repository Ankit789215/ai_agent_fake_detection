# AppShield AI Agent

An autonomous AI agent for detecting cracked or repackaged Android APKs. This agent scans directories for APK files, analyzes them for signs of tampering, and logs evidence.

## Features

- **Autonomous Scanning**: Recursively scans directories for APK files.
- **Certificate Verification**: Checks APK certificates against an allowlist.
- **Fuzzy Similarity**: Compares APKs to a canonical version using ssdeep hashing.
- **Evidence Collection**: Saves detection results, logs, and copies of suspicious APKs.
- **Webhook Alerts**: Sends notifications to webhooks (e.g., Slack, Discord).
- **Parallel Processing**: Uses joblib for efficient multi-core analysis.
- **Configurable**: Supports command-line arguments and JSON config files.

## Installation

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Ensure androguard is installed (optional for certificate checks):
   ```bash
   pip install androguard
   ```

## Usage

### Command Line

```bash
python appshield_agent.py --directory /path/to/scan --canonical /path/to/canonical.apk --allowlist fingerprint1 fingerprint2 --webhook https://hooks.slack.com/... --threshold 70
```

### Config File

Create a `config.json` file:

```json
{
  "directory": "/path/to/scan",
  "canonical_apk": "/path/to/canonical.apk",
  "cert_allowlist": ["fingerprint1", "fingerprint2"],
  "webhook_url": "https://hooks.slack.com/...",
  "fuzzy_threshold": 70
}
```

Then run:

```bash
python appshield_agent.py
```

## Arguments

- `--directory`: Directory to scan for APK files (required).
- `--canonical`: Path to canonical APK for comparison.
- `--allowlist`: Certificate allowlist (SHA256 fingerprints).
- `--webhook`: Webhook URL for alerts.
- `--threshold`: Fuzzy similarity threshold (default: 70).
- `--config`: Path to config JSON file (default: config.json).

## Output

- Evidence is saved in `appshield_evidence/`:
  - `{sha256}.json`: Detection results.
  - `{sha256}.apk`: Copy of the APK.
  - `detections.log`: Log of all detections.

## Detection Logic

- **Certificate Mismatch**: APK certificate not in allowlist.
- **Fuzzy Similarity**: High similarity to canonical APK with certificate mismatch indicates cracking.
- **Confidence Levels**: High (cracked), Medium (likely repackaged), Low (clean).

## Agentic Behavior

This agent operates autonomously:
- Scans specified directories periodically or on-demand.
- Processes APKs in parallel for efficiency.
- Logs and alerts on detections without human intervention.
- Can be integrated into CI/CD pipelines or scheduled tasks.

## Requirements

- Python 3.7+
- androguard (for certificate checks)
- ssdeep
- joblib
- requests
