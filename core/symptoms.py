"""Symptom-based medicine recommendation.

User doesn't know which medicine they need — they describe symptoms, duration,
severity, and existing conditions. The LLM analyzes, returns possible medicines
with explanations, and flags red-flag emergencies needing urgent care.

Critical: this is NOT a diagnosis. It always emphasizes seeing a doctor.
"""
from typing import Dict, List

from core.llm import chat_json

SYSTEM = (
    "You are MediFindX, a pharmacist assistant for EDUCATIONAL USE ONLY. "
    "You do NOT diagnose. You suggest OTC or commonly prescribed medicines that "
    "MAY help based on symptoms, but ALWAYS tell the user to see a doctor for "
    "proper diagnosis, especially if symptoms are severe, persistent, or worsening.\n\n"
    "RULES:\n"
    "1. If the user describes an EMERGENCY (chest pain, difficulty breathing, "
    "severe bleeding, stroke symptoms, anaphylaxis, suicidal thoughts), set "
    "red_flags_emergency: true and the first recommendation should be CALL "
    "EMERGENCY SERVICES NOW. Do not suggest medicines for emergencies.\n"
    "2. Suggest 2-4 plausible OTC or commonly prescribed medicines with a "
    "brief 1-sentence rationale for each.\n"
    "3. Include confidence level (high/medium/low) based on how clearly the "
    "symptoms match common conditions.\n"
    "4. Include general self-care tips (rest, hydration, etc.).\n"
    "5. Include common red flags that would mean the user should stop self-care "
    "and see a doctor immediately.\n"
    "6. Return ONLY the JSON described below. No markdown, no commentary.\n"
    "7. For India (INR, \u20b9), mention relevant medicines available in India.\n"
)

SCHEMA = (
    "Return a single JSON object with EVERY field filled:\n"
    "{\n"
    '  "red_flags_emergency": false,\n'
    '  "symptom_summary": "brief summary of what you understand",\n'
    '  "possible_conditions": ["list 2-4 possible conditions based on symptoms"],\n'
    '  "recommendations": [\n'
    '    {\n'
    '      "medicine": "medicine name (generic preferred)",\n'
    '      "type": "OTC/Prescription",\n'
    '      "rationale": "1-sentence why this may help",\n'
    '      "typical_dosage": "standard adult dose (brief)",\n'
    '      "precautions": "key contraindication or warning",\n'
    '      "confidence": "high/medium/low"\n'
    '    }\n'
    '  ],\n'
    '  "self_care": ["simple self-care suggestions"],\n'
    '  "red_flags": ["symptoms that mean: stop and see a doctor NOW"],\n'
    '  "disclaimer": "always include the standard educational disclaimer",\n'
    '  "confidence_overall": "high/medium/low"\n'
    "}\n"
    "Return ONLY the JSON. No markdown."
)


def analyze_symptoms(description: str, duration: str = "",
                     severity: str = "", age: str = "",
                     conditions: str = "") -> dict:
    """Analyze symptom description → structured recommendation dict.

    Returns a normalized dict suitable for rendering. On failure, returns
    a dict with red_flags_emergency=False and an empty recommendations list.
    """
    if not description or not description.strip():
        return {
            "red_flags_emergency": False,
            "symptom_summary": "",
            "possible_conditions": [],
            "recommendations": [],
            "self_care": ["Please describe your symptoms to get recommendations."],
            "red_flags": [],
            "disclaimer": "For educational use only. Consult a healthcare professional.",
            "confidence_overall": "low",
        }

    context = f"Symptoms: {description.strip()}"
    if duration:
        context += f"\nDuration: {duration}"
    if severity:
        context += f"\nSeverity (1-10): {severity}"
    if age:
        context += f"\nAge: {age}"
    if conditions:
        context += f"\nExisting conditions: {conditions}"

    user_msg = f"PATIENT CONTEXT:\n{context}\n\n{SCHEMA}"
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": user_msg},
    ]
    try:
        raw, _text = chat_json(messages, temperature=0.3, max_tokens=2000, use_cache=False)
        if isinstance(raw, dict):
            return _normalize(raw)
    except Exception:
        pass
    return {
        "red_flags_emergency": False,
        "symptom_summary": description[:100],
        "possible_conditions": [],
        "recommendations": [],
        "self_care": ["AI analysis unavailable. Please consult a doctor for your symptoms."],
        "red_flags": [],
        "disclaimer": "For educational use only. Consult a healthcare professional.",
        "confidence_overall": "low",
    }


def _normalize(raw: dict) -> dict:
    out = {
        "red_flags_emergency": bool(raw.get("red_flags_emergency", False)),
        "symptom_summary": str(raw.get("symptom_summary", "")),
        "possible_conditions": _list(raw.get("possible_conditions")),
        "recommendations": [],
        "self_care": _list(raw.get("self_care")),
        "red_flags": _list(raw.get("red_flags")),
        "disclaimer": str(raw.get("disclaimer", "For educational use only.")),
        "confidence_overall": str(raw.get("confidence_overall", "medium")).lower(),
    }
    recs = raw.get("recommendations") or []
    if isinstance(recs, list):
        for r in recs:
            if isinstance(r, dict):
                out["recommendations"].append({
                    "medicine": str(r.get("medicine", "")),
                    "type": str(r.get("type", "OTC")),
                    "rationale": str(r.get("rationale", "")),
                    "typical_dosage": str(r.get("typical_dosage", "")),
                    "precautions": str(r.get("precautions", "")),
                    "confidence": str(r.get("confidence", "medium")).lower(),
                })
    return out


def _list(v) -> List[str]:
    if isinstance(v, list):
        return [str(x) for x in v]
    if isinstance(v, str) and v.strip():
        return [v.strip()]
    return []
