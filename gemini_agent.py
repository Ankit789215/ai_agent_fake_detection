import google.generativeai as genai
import json

genai.configure(api_key="AIzaSyAxvAloAdaXhCwenPrT0Bv7YhMtDp_GuNU")

model = genai.GenerativeModel("gemini-pro")

def agentic_reasoning(ml_outputs, apk_info):
    prompt = f"""
    You are an APK Security Analysis Agent.

    ML model outputs:
    {json.dumps(ml_outputs, indent=2)}

    APK metadata:
    {json.dumps(apk_info, indent=2)}

    Decide:
    - final verdict (safe / modded / malicious)
    - confidence score 0–1
    - reasoning
    - recommended_action

    Respond only as JSON:
    {{
      "verdict": "",
      "confidence": 0.0,
      "reasoning": "",
      "recommended_action": ""
    }}
    """

    response = model.generate_content(prompt)
    return response.text
