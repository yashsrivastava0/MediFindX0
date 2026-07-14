"""Agent I - Orchestrator & Aggregator.

Makes ONE comprehensive structured LLM call per search (grounding + patient
context injected), then normalizes the result. This single-call design keeps
free-tier rate limits happy and latency low while preserving the multi-agent
narrative (B/C/D/G consume slices of this canonical analysis).

If the LLM is unavailable or rate-limited, it falls back to a grounded-only
report (RxNorm/FDA/Wikipedia) so the app never shows nothing.
"""
import json
from datetime import datetime
from typing import Dict, Optional, Tuple

import config
from agents import llm_client
from agents.grounding import gather_grounding
from agents.prompts import analysis_prompt
from agents.schemas import normalize_analysis, EMPTY

# In-process cache of the last full analysis (key: lowercased name+ctx)
_last_analysis: Dict[str, dict] = {}


def _ctx_key(name: str, ctx: dict) -> str:
    return (name or "").strip().lower() + "|" + json.dumps(ctx or {}, sort_keys=True)


def analyze_medicine(medicine_name: str,
                     patient_ctx: Optional[dict] = None,
                     force_refresh: bool = False) -> Tuple[dict, dict, str]:
    """Run the full analysis pipeline.

    Returns (analysis_dict, grounding_dict, error_str).
    `analysis_dict` is always a complete normalized schema dict.
    """
    patient_ctx = patient_ctx or {}
    name = (medicine_name or "").strip()
    if not name:
        return normalize_analysis({}), {}, "Please enter a medicine name to analyze."

    key = _ctx_key(name, patient_ctx)
    if not force_refresh and key in _last_analysis:
        cached = _last_analysis[key]
        return cached["analysis"], cached["grounding"], cached.get("error", "")

    grounding = gather_grounding(name)

    if not config.has_openrouter():
        err = "OPENROUTER_API_KEY not set. Showing grounded data only."
        d = _grounded_only(name, grounding)
        _last_analysis[key] = {"analysis": d, "grounding": grounding, "error": err}
        return d, grounding, err

    messages = analysis_prompt(name, grounding, patient_ctx)
    try:
        raw, _txt = llm_client.chat_json(
            messages, temperature=0.2, max_tokens=2600, use_cache=True)
        if not isinstance(raw, dict):
            raise RuntimeError("LLM did not return valid JSON.")
        d = normalize_analysis(raw)
        # Backfill confidence-down if no grounding matched
        if not grounding.get("sources_found") and d["medicine"]["confidence"] == "high":
            d["medicine"]["confidence"] = "medium"
        err = ""
    except Exception as e:
        err = f"AI analysis unavailable ({str(e)[:80]}). Showing grounded data."
        d = _grounded_only(name, grounding)
    _last_analysis[key] = {"analysis": d, "grounding": grounding, "error": err}
    return d, grounding, err


def _grounded_only(name: str, grounding: dict) -> dict:
    """Build a normalized report purely from grounding APIs (no LLM)."""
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
    d["price"]["note"] = "Indicative pricing requires AI analysis (currently unavailable)."
    d["disclaimer"] = config.DISCLAIMER + " (Grounded-only mode: AI synthesis was unavailable.)"
    return d


# ---- Slice accessors (preserve modular agent story) ----
def get_full_analysis(name: str, ctx: Optional[dict] = None) -> Tuple[dict, str]:
    a, _g, err = analyze_medicine(name, ctx)
    return a, err


def aggregate_results_with_patient_info(detected_name, info_result, price_result,
                                        alt_result, dosing_result, faq_result,
                                        patient_name, patient_gender, patient_age,
                                        patient_weight):
    """Backward-compatible aggregator used by the legacy Dashboard flow.

    Re-runs a fresh analysis from the medicine name + patient info so the
    dashboard always reflects a coherent, personalized report.
    """
    ctx = {
        "age": patient_age if patient_age else None,
        "weight": patient_weight if patient_weight else None,
        "gender": patient_gender if patient_gender and patient_gender != "Prefer not to say" else "",
    }
    analysis, _g, err = analyze_medicine(detected_name, ctx)
    # Stamp the generated time onto the disclaimer for dashboard context
    analysis["_generated"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return analysis, err


def aggregate_results(detected_name, info_result, price_result, alt_result,
                      dosing_result, faq_result):
    return aggregate_results_with_patient_info(
        detected_name, info_result, price_result, alt_result,
        dosing_result, faq_result, "", "", None, None)
