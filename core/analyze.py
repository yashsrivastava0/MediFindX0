"""Unified medicine analysis pipeline (replaces agents B/C/D/G/I).

One structured LLM call combines: info, pricing, alternatives, dosing with
patient context. Facts are grounded in RxNorm + openFDA + Wikipedia before
the LLM synthesizes. Graceful fallback to grounded-only if no LLM available.
"""
from datetime import datetime
from typing import Dict, Tuple

import config
from core.llm import chat_json
from core.grounding import gather_grounding, grounding_as_text
from core.schemas import normalize_analysis, EMPTY

SYSTEM_PROMPT = (
    "You are MediFindX, an evidence-aware pharmacist assistant for educational use. "
    "You help users understand medicines: what they are, how they work, safe dosing, "
    "side effects, interactions, alternatives, and indicative pricing in India.\n\n"
    "RULES:\n"
    "1. Use ONLY verified grounding facts provided below when available. Synthesize "
    "in clear language; never contradict grounded data.\n"
    "2. If grounding is missing or confidence is low, say so explicitly. NEVER "
    "fabricate dosages, prices, or statistics.\n"
    "3. Pricing is INDICATIVE only for India (INR, \u20b9). Give a realistic range "
    "for a common pack (e.g. strip of 10 tablets) and label it 'indicative'.\n"
    "4. Always include: common vs SERIOUS side effects, interactions with severity, "
    "red-flag symptoms needing urgent medical attention.\n"
    "5. Personalize dosing/precautions when patient context (age, weight, conditions "
    "pregnancy) is provided.\n"
    "6. Write in plain language. Explain clinical terms in brackets.\n"
    "7. Return ONLY the JSON object described below. No markdown, no commentary.\n"
    f"\nStandard disclaimer: \"{config.DISCLAIMER}\"\n"
)

SCHEMA_PROMPT = (
    "Return a single JSON object with EVERY field filled (use \"\" or [] if unknown):\n"
    "{\n"
    "  \"medicine\": { \"name\":\"\", \"canonical_name\":\"\", \"active_ingredient\":\"\",\n"
    "    \"drug_class\":\"\", \"form\":\"\", \"type\":\"OTC or Prescription\",\n"
    "    \"pregnancy_category\":\"\", \"controlled\":false, \"confidence\":\"high|medium|low\" },\n"
    "  \"overview\":\"2-4 sentence plain-language summary\",\n"
    "  \"uses\":[\"\"], \"mechanism\":\"\",\n"
    "  \"dosage\": { \"adult\":\"\", \"pediatric\":\"\", \"max_daily\":\"\",\n"
    "    \"personalized\":\"based on patient context, or empty\", \"notes\":[\"\"] },\n"
    "  \"side_effects\": { \"common\":[\"\"], \"serious\":[\"\"] },\n"
    "  \"precautions\":[\"\"],\n"
    "  \"interactions\": [ {\"drug\":\"\", \"severity\":\"mild|moderate|severe\", \"note\":\"\"} ],\n"
    "  \"alternatives\": [ {\"name\":\"\", \"type\":\"Generic|Therapeutic|Brand\",\n"
    "    \"rationale\":\"\", \"savings\":\"\", \"considerations\":\"\"} ],\n"
    "  \"price\": { \"currency\":\"INR\", \"range\":\"e.g. \u20b945-\u20b9120 (strip of 10)\",\n"
    "    \"note\":\"indicative disclaimer\", \"sources\":[\"\"] },\n"
    "  \"red_flags\":[\"\"], \"storage\":\"\", \"disclaimer\":\"\"\n"
    "}\n"
    "Return ONLY the JSON."
)

_last: Dict[str, dict] = {}


def analyze(medicine_name: str, patient_ctx: dict = None,
            force_refresh: bool = False) -> Tuple[dict, dict, str]:
    """Run full analysis: grounding → LLM synthesis → normalization.

    Returns (normalized_analysis_dict, grounding_dict, error_string).
    """
    patient_ctx = patient_ctx or {}
    name = (medicine_name or "").strip()
    if not name:
        return normalize_analysis({}), {}, "Please enter a medicine name."

    key = name.lower() + "|" + str(sorted(patient_ctx.items()))
    if not force_refresh and key in _last:
        return _last[key]["analysis"], _last[key]["grounding"], _last[key].get("error", "")

    grounding = gather_grounding(name)
    if not config.has_any_llm():
        err = "No LLM API key configured. Showing grounded data."
        d = _grounded(name, grounding)
        _last[key] = {"analysis": d, "grounding": grounding, "error": err}
        return d, grounding, err

    ctx_parts = []
    if patient_ctx.get("age"):
        ctx_parts.append(f"Age: {patient_ctx['age']} y")
    if patient_ctx.get("weight"):
        ctx_parts.append(f"Weight: {patient_ctx['weight']} kg")
    if patient_ctx.get("gender"):
        ctx_parts.append(f"Gender: {patient_ctx['gender']}")
    if patient_ctx.get("pregnant"):
        ctx_parts.append("Pregnant/breastfeeding: yes (be cautious)")
    if patient_ctx.get("conditions"):
        ctx_parts.append(f"Conditions: {patient_ctx['conditions']}")
    if patient_ctx.get("current_meds"):
        ctx_parts.append(f"Current meds: {patient_ctx['current_meds']}")
    ctx_str = " | ".join(ctx_parts) if ctx_parts else "None (give standard adult guidance)"

    user_msg = (
        f"Medicine: {name}\n"
        f"GROUNDING (verified facts — do not contradict):\n{grounding_as_text(grounding)}\n\n"
        f"PATIENT CONTEXT: {ctx_str}\n\n"
        f"{SCHEMA_PROMPT}"
    )
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_msg},
    ]
    try:
        raw, _txt = chat_json(messages, temperature=0.2, max_tokens=4000, use_cache=True)
        if not isinstance(raw, dict):
            raise RuntimeError("LLM did not return valid JSON")
        d = normalize_analysis(raw)
        if not grounding.get("sources_found") and d["medicine"]["confidence"] == "high":
            d["medicine"]["confidence"] = "medium"
        err = ""
    except Exception as e:
        err = f"AI unavailable ({str(e)[:80]}). Showing grounded data."
        d = _grounded(name, grounding)
    _last[key] = {"analysis": d, "grounding": grounding, "error": err}
    return d, grounding, err


def _grounded(name: str, grounding: dict) -> dict:
    fda = grounding.get("openfda", {})
    rx = grounding.get("rxnorm", {})
    d = normalize_analysis(EMPTY)
    d["medicine"]["name"] = name
    d["medicine"]["canonical_name"] = rx.get("canonical", "")
    d["medicine"]["active_ingredient"] = fda.get("active_ingredient", "")
    d["medicine"]["type"] = "OTC"
    d["medicine"]["confidence"] = "low"
    d["overview"] = grounding.get("wikipedia", "") or f"Grounded data for {name}."
    d["uses"] = [fda.get("purpose", "")] if fda.get("purpose") else []
    d["dosage"]["adult"] = fda.get("dosage", "")
    d["side_effects"]["serious"] = fda.get("warnings", [])[:3]
    d["price"]["note"] = "Pricing unavailable (AI analysis needed)."
    d["disclaimer"] = config.DISCLAIMER + " (Grounded-only mode.)"
    return d
