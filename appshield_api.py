from gemini_agent import agentic_reasoning
import json

from fastapi import FastAPI, UploadFile, File, Form
import joblib
import pandas as pd
import uvicorn
import os
from pathlib import Path


class DummyModel:
    """Fallback model when real models are missing. Always predicts safe (0)."""
    def predict(self, X):
        # return array-like predictions (all zeros)
        return [0 for _ in range(len(X))]

app = FastAPI()

# Load ML models (use path relative to this file to avoid CWD issues)
base_dir = Path(__file__).resolve().parent
model_path = base_dir / "training_data" / "apk_ml_models.pkl"

if model_path.exists():
    try:
        models = joblib.load(str(model_path))
        # support both dict-style and previous structure
        rf = models.get("rf") if isinstance(models, dict) and "rf" in models else models["models"]["RandomForest"]["model"] if isinstance(models, dict) and "models" in models and "RandomForest" in models["models"] else models["rf"] if isinstance(models, dict) and "rf" in models else models
        gb = models.get("gb") if isinstance(models, dict) and "gb" in models else models["models"]["GradientBoosting"]["model"] if isinstance(models, dict) and "models" in models and "GradientBoosting" in models["models"] else models["gb"] if isinstance(models, dict) and "gb" in models else models
        nn = models.get("nn") if isinstance(models, dict) and "nn" in models else models["models"]["NeuralNetwork"]["model"] if isinstance(models, dict) and "models" in models and "NeuralNetwork" in models["models"] else models["nn"] if isinstance(models, dict) and "nn" in models else models
        print(f"Loaded models from {model_path}")
    except Exception as e:
        print(f"Error loading models: {e}")
        rf = gb = nn = DummyModel()
else:
    print(f"Model file not found at {model_path}. Starting with dummy models.")
    rf = gb = nn = DummyModel()

# -----------------------------
# Feature Extraction (Basic Demo)
# -----------------------------
def extract_features(apk_bytes):
    # Replace with real androguard features in future
    return pd.DataFrame([{
        "file_size": len(apk_bytes),
        "permissions_count": 10,
        "activities_count": 5
    }])

# -----------------------------
# 1️⃣ Fraud Detection API
# -----------------------------
@app.post("/detect")
async def detect(apkFile: UploadFile = File(...)):
    apk_bytes = await apkFile.read()

    # Step 1 — Extract features
    features = extract_features(apk_bytes)

    # Step 2 — ML model predictions
    rf_pred = int(rf.predict(features)[0])
    gb_pred = int(gb.predict(features)[0])
    nn_pred = int(nn.predict(features)[0])

    ml_outputs = {
        "rf": rf_pred,
        "gb": gb_pred,
        "nn": nn_pred,
        "total_votes": rf_pred + gb_pred + nn_pred
    }

    # Step 3 — APK metadata for LLM
    apk_info = {
        "file_name": apkFile.filename,
        "file_size": len(apk_bytes),
        "features_used": list(features.columns)
    }

    # Step 4 — Gemini Agent Reasoning
    agent_json = agentic_reasoning(ml_outputs, apk_info)

    try:
        agent_result = json.loads(agent_json)
    except:
        agent_result = {
            "verdict": "error",
            "confidence": 0,
            "reasoning": agent_json,
            "recommended_action": "manual_review"
        }

    # Step 5 — Combine ML + Agent output
    return {
        "ml_model_votes": ml_outputs,
        "agentic_ai": agent_result
    }

# 2️⃣ Report API (Fraud APK)
# N8N will call this when fraud == true
# -----------------------------
@app.post("/report")
async def report_fraud(
    fileName: str = Form(...),
    fraudScore: int = Form(...),
    reason: str = Form("Detected as Modified")
):
    report_path = "fraud_reports"
    os.makedirs(report_path, exist_ok=True)

    with open(f"{report_path}/{fileName}.txt", "w") as f:
        f.write(f"APK Name: {fileName}\n")
        f.write(f"Fraud Score: {fraudScore}\n")
        f.write(f"Reason: {reason}\n")

    return {
        "message": "Fraud report stored",
        "file": f"{fileName}.txt"
    }


# -----------------------------
# 3️⃣ Delete API
# N8N will call this after reporting
# -----------------------------
@app.post("/delete")
async def delete_apk(filePath: str = Form(...)):
    try:
        if os.path.exists(filePath):
            os.remove(filePath)
            return {"message": "APK deleted successfully"}
        else:
            return {"error": "File not found"}
    except Exception as e:
        return {"error": str(e)}


# -----------------------------
# Run Server
# -----------------------------
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8507)
