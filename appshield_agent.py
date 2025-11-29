import os
import json
import hashlib
import shutil
import time
import argparse
try:
    import ssdeep
    SSDEEP_AVAILABLE = True
except ImportError:
    ssdeep = None
    SSDEEP_AVAILABLE = False
try:
    import requests
    REQUESTS_AVAILABLE = True
except Exception:
    requests = None
    REQUESTS_AVAILABLE = False
import urllib.request
from pathlib import Path
try:
    import joblib
    from joblib import Parallel, delayed
    JOBLIB_AVAILABLE = True
except ImportError:
    joblib = None
    Parallel = None
    delayed = None
    JOBLIB_AVAILABLE = False

# Optional: try androguard for certificate fingerprints
try:
    from androguard.core.apk import APK
    ANDROGUARD_AVAILABLE = True
except Exception:
    ANDROGUARD_AVAILABLE = False

# Evidence directory
EVIDENCE_DIR = "appshield_evidence"
os.makedirs(EVIDENCE_DIR, exist_ok=True)
LOG_PATH = os.path.join(EVIDENCE_DIR, "detections.log")

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

def get_cert_fingerprint(apk_path):
    if not ANDROGUARD_AVAILABLE:
        return None
    try:
        a = APK(apk_path)
        certs = a.get_certificates()
        if not certs:
            return None
        cert = certs[0]
        if hasattr(cert, "sha256_fingerprint"):
            return cert.sha256_fingerprint().replace(":", "").lower()
        return hashlib.sha256(cert.original).hexdigest()
    except Exception:
        return None

def fuzzy_similarity(a, b):
    try:
        return ssdeep.compare(ssdeep.hash_from_file(a), ssdeep.hash_from_file(b))
    except Exception:
        return 0

def detect_repackaging(suspect_apk, canonical_apk=None, cert_allowlist=None, fuzzy_threshold=70):
    res = {
        "suspect": suspect_apk,
        "sha256": sha256_file(suspect_apk),
        "time": time.strftime("%Y-%m-%d %H:%M:%S"),
        "indicators": [],
        "is_cracked": False
    }
    fp = get_cert_fingerprint(suspect_apk)
    res["cert_fingerprint"] = fp

    # Certificate check
    if fp is None:
        res["indicators"].append("no_certificate")
    elif cert_allowlist and fp not in [x.lower() for x in cert_allowlist]:
        res["indicators"].append("certificate_mismatch")
    else:
        res["indicators"].append("certificate_ok")

    # Fuzzy compare
    sim = None
    if canonical_apk and os.path.exists(canonical_apk):
        sim = fuzzy_similarity(suspect_apk, canonical_apk)
        res["fuzzy_similarity"] = sim
        res["indicators"].append(f"fuzzy_{sim}")
        if sim >= fuzzy_threshold and "certificate_mismatch" in res["indicators"]:
            res["is_cracked"] = True

    # If only cert mismatch, flag medium confidence
    if "certificate_mismatch" in res["indicators"] and not res["is_cracked"]:
        res["note"] = "Medium confidence — likely repackaged"
    return res

def take_action(detection, suspect_apk, webhook_url=None):
    sha = detection['sha256']
    record = os.path.join(EVIDENCE_DIR, f"{sha}.json")
    with open(record, "w") as f:
        json.dump(detection, f, indent=2)
    shutil.copy2(suspect_apk, os.path.join(EVIDENCE_DIR, f"{sha}.apk"))
    with open(LOG_PATH, "a") as f:
        f.write(json.dumps(detection) + "\n")
    print(f"[+] Evidence saved: {record}")
    if webhook_url:
        payload = {
            "content": f"⚠️ AppShield Alert: {os.path.basename(suspect_apk)} cracked={detection['is_cracked']}"
        }
        if REQUESTS_AVAILABLE and requests is not None:
            try:
                requests.post(webhook_url, json=payload, timeout=10)
            except Exception as e:
                print("Webhook error (requests):", e)
        else:
            try:
                data = json.dumps(payload).encode("utf-8")
                req = urllib.request.Request(webhook_url, data=data, headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=10) as resp:
                    resp.read()
            except Exception as e:
                print("Webhook error (urllib):", e)

def process_apk(apk_path, canonical_apk, cert_allowlist, fuzzy_threshold, webhook_url):
    print(f"Analyzing: {apk_path}")
    detection = detect_repackaging(str(apk_path), canonical_apk, cert_allowlist, fuzzy_threshold)
    take_action(detection, str(apk_path), webhook_url)
    
    result = "CLEAN"
    if detection['is_cracked']:
        result = "CRACKED"
    elif "no_certificate" in detection['indicators']:
        result = "SUSPICIOUS (No Certificate)"
    elif "certificate_mismatch" in detection['indicators']:
        result = "SUSPICIOUS (Certificate Mismatch)"

    print(f"Result: {result}")
    return detection

def scan_directory(directory, canonical_apk=None, cert_allowlist=None, webhook_url=None, fuzzy_threshold=70, parallel=True):
    evidence_path = str(Path(EVIDENCE_DIR).resolve())
    apk_files = [p for p in Path(directory).rglob("*.apk") if not str(p.resolve()).startswith(evidence_path)]

    if not apk_files:
        print("No APK files found in the directory.")
        return

    print(f"Found {len(apk_files)} APK files. Starting analysis...")

    if parallel and JOBLIB_AVAILABLE:
        # Use parallel processing
        print("Using parallel processing.")
        results = Parallel(n_jobs=-1)(delayed(process_apk)(str(apk_path), canonical_apk, cert_allowlist, fuzzy_threshold, webhook_url) for apk_path in apk_files)
    else:
        if parallel and not JOBLIB_AVAILABLE:
            print("Warning: 'joblib' is not installed. Falling back to sequential processing. For faster analysis, run 'pip install joblib'.")
        # Sequential processing
        print("Using sequential processing.")
        results = [process_apk(str(apk_path), canonical_apk, cert_allowlist, fuzzy_threshold, webhook_url) for apk_path in apk_files]

    print("Scan complete.")

def load_config(config_path="config.json"):
    if os.path.exists(config_path):
        with open(config_path, "r") as f:
            return json.load(f)
    return {}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AppShield Agent: Autonomous APK Crack/Repackage Detector")
    parser.add_argument("--directory", help="Directory to scan for APK files")
    parser.add_argument("--canonical", help="Path to canonical APK for comparison")
    parser.add_argument("--allowlist", nargs='*', help="Certificate allowlist (SHA256 fingerprints)")
    parser.add_argument("--webhook", help="Webhook URL for alerts")
    parser.add_argument("--threshold", type=int, default=70, help="Fuzzy similarity threshold (default: 70)")
    parser.add_argument("--config", help="Path to config JSON file")

    args = parser.parse_args()

    config = load_config(args.config or "config.json")

    # Override config with command line args if provided
    directory = args.directory or config.get("directory")
    canonical = args.canonical or config.get("canonical_apk")
    allowlist = args.allowlist or config.get("cert_allowlist")
    webhook = args.webhook or config.get("webhook_url")
    threshold = args.threshold if args.threshold != 70 else config.get("fuzzy_threshold", 70)

    if not directory:
        print("Error: Directory to scan is required. Provide via --directory or config.json")
        exit(1)

    scan_directory(directory, canonical, allowlist, webhook, threshold)