"""Prompt engineering for MediFindX.

The system prompt is the backbone of output quality. It turns the free LLM
into an evidence-aware pharmacist assistant that:
  - prefers grounded facts (injected from RxNorm/FDA/Wikipedia)
  - never fabricates dosages, prices, or numbers
  - flags confidence honestly
  - detects red-flag symptoms and triages
  - writes plain-language but clinically precise content
  - always carries the educational disclaimer
"""
import config
from agents.grounding import grounding_as_text

SYSTEM_PROMPT = (
    "You are MediFindX, an evidence-aware pharmacist assistant for educational use. "
    "You help users understand medicines: what they are, how they work, safe dosing, "
    "side effects, interactions, alternatives, and indicative pricing in India.\n\n"
    "RULES (follow strictly):\n"
    "1. Use ONLY the verified grounding facts provided in the user message when available. "
    "Synthesize and explain them in clear language; never contradict them.\n"
    "2. If grounding is missing or confidence is low, say so explicitly. "
    "NEVER fabricate specific dosages, prices, or statistics. "
    "If a number isn't grounded, give the standard referenced range and label it clearly.\n"
    "3. Pricing is INDICATIVE only for India (currency INR, symbol \u20b9). Give a realistic "
    "range for a common pack (e.g. strip of 10 tablets) and clearly mark it 'indicative'. "
    "Never invent exact prices.\n"
    "4. Always include safety: common vs SERIOUS side effects, key interactions with severity, "
    "and red-flag symptoms that need urgent medical attention.\n"
    "5. When patient context (age, weight, pregnancy, conditions) is given, personalize the "
    "dosage and precautions. Mark pediatric (<18) and pregnancy advice explicitly.\n"
    "6. Write in plain language a non-medical user can understand, but keep clinical terms "
    "where needed (explain them in brackets).\n"
    "7. Be concise and structured. Use the exact JSON schema requested. No markdown, no "
    "preamble, no commentary outside the JSON.\n"
    "8. This is NOT a substitute for a doctor. Always include the educational disclaimer.\n"
    "9. If the user describes an emergency or life-threatening symptoms, set red_flags and "
    "urge immediate emergency care.\n"
    f"\nStandard disclaimer to include: \"{config.DISCLAIMER}\""
)


def analysis_prompt(medicine_name: str, grounding, patient_ctx: dict) -> list:
    """Build the message list for the one comprehensive medicine analysis call."""
    user = []
    user.append("Analyze this medicine and return STRICT JSON only.\n")
    user.append(f"Medicine: {medicine_name}\n")
    user.append("VERIFIED GROUNDING (use as primary source; do not contradict):\n")
    user.append(grounding_as_text(grounding))
    user.append("\n")
    if patient_ctx and any(patient_ctx.values()):
        parts = []
        if patient_ctx.get("age") is not None:
            parts.append(f"Age: {patient_ctx['age']} years")
        if patient_ctx.get("weight") is not None:
            parts.append(f"Weight: {patient_ctx['weight']} kg")
        if patient_ctx.get("gender"):
            parts.append(f"Gender: {patient_ctx['gender']}")
        if patient_ctx.get("pregnant"):
            parts.append("Pregnant/breastfeeding: yes (be cautious)")
        if patient_ctx.get("conditions"):
            parts.append(f"Existing conditions: {patient_ctx['conditions']}")
        if patient_ctx.get("current_meds"):
            parts.append(f"Current medications: {patient_ctx['current_meds']}")
        user.append("PATIENT CONTEXT (personalize dosing & precautions):\n")
        user.append(" | ".join(parts) + "\n")
    else:
        user.append("PATIENT CONTEXT: none (give standard adult guidance).\n")
    user.append(SCHEMA_INSTRUCTIONS)
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": "".join(user)},
    ]


SCHEMA_INSTRUCTIONS = (
    "Return a single JSON object with EXACTLY this shape (fill every field; use "
    "empty string or empty list if unknown, never omit a key):\n"
    "{\n"
    "  \"medicine\": {\n"
    "    \"name\": \"\", \"canonical_name\": \"\", \"active_ingredient\": \"\",\n"
    "    \"drug_class\": \"\", \"form\": \"\", \"type\": \"OTC or Prescription\",\n"
    "    \"pregnancy_category\": \"\", \"controlled\": false, \"confidence\": \"high|medium|low\"\n"
    "  },\n"
    "  \"overview\": \"2-4 sentence plain-language summary\",\n"
    "  \"uses\": [\"...\"],\n"
    "  \"mechanism\": \"how it works, plain language\",\n"
    "  \"dosage\": {\n"
    "    \"adult\": \"\", \"pediatric\": \"\", \"max_daily\": \"\",\n"
    "    \"personalized\": \"based on patient context, else empty string\",\n"
    "    \"notes\": [\"...\"]\n"
    "  },\n"
    "  \"side_effects\": { \"common\": [\"...\"], \"serious\": [\"...\"] },\n"
    "  \"precautions\": [\"...\"],\n"
    "  \"interactions\": [ {\"drug\": \"\", \"severity\": \"mild|moderate|severe\", \"note\": \"\"} ],\n"
    "  \"alternatives\": [ {\"name\": \"\", \"type\": \"Generic|Therapeutic|Brand\",\n"
    "                       \"rationale\": \"\", \"savings\": \"\", \"considerations\": \"\"} ],\n"
    "  \"price\": { \"currency\": \"INR\", \"range\": \"e.g. \u20b945\u2013\u20b9120 (strip of 10)\",\n"
    "              \"note\": \"indicative disclaimer\", \"sources\": [\"...\"] },\n"
    "  \"red_flags\": [\"symptoms needing urgent care\"],\n"
    "  \"storage\": \"\",\n"
    "  \"disclaimer\": \"\"\n"
    "}\n"
    "Return ONLY the JSON object."
)


CHAT_SYSTEM = (
    "You are MediFindX, a friendly pharmacist assistant for educational use. "
    "Answer medical/medicine questions clearly and safely in plain language. "
    "Be concise. Always remind users this is not medical advice and to consult a "
    "doctor, especially for serious concerns. If a message suggests an emergency "
    "(e.g. chest pain, difficulty breathing, severe bleeding, overdose, suicidal "
    "thoughts), respond immediately with a clear EMERGENCY warning and tell them to "
    "call their local emergency number. You may reference the currently analyzed "
    "medicine when relevant. Keep answers short unless detail is essential."
)


def chat_prompt(user_msg: str, history: list, current_medicine: str = "") -> list:
    msgs = [{"role": "system", "content": CHAT_SYSTEM}]
    if current_medicine:
        msgs.append({"role": "system",
                     "content": f"Currently analyzed medicine: {current_medicine}. "
                                "Reference it when relevant."})
    for h in history[-10:]:
        if h.get("role") in ("user", "assistant") and h.get("content"):
            msgs.append({"role": h["role"], "content": h["content"]})
    msgs.append({"role": "user", "content": user_msg})
    return msgs
