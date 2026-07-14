"""Agent G - Dosing Advisor.

Returns personalized dosing based on patient context (age, weight, conditions,
pregnancy). The LLM personalizes within the canonical analysis; this agent
renders the dosage slice. Grounded by openFDA official dosage where available.
"""
from typing import Optional
from agents.agent_i_aggregator import analyze_medicine
from agents.renderer import render_dosing


def get_dosing_info(product_name: str, age=None, weight=None,
                    patient_ctx: Optional[dict] = None,
                    analysis: Optional[dict] = None) -> str:
    if not product_name or not product_name.strip():
        return "<p>Please enter a valid medicine name for dosing.</p>"
    ctx = patient_ctx or {}
    if age:
        ctx["age"] = age
    if weight:
        ctx["weight"] = weight
    if analysis is None:
        analysis, _g, _err = analyze_medicine(product_name, ctx)
    return render_dosing(analysis)
