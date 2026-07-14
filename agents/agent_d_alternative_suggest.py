"""Agent D - Alternative Suggest.

Suggests generic, therapeutic, and brand alternatives with rationale, savings,
and considerations. LLM-derived and rendered as a comparison table. Consumes a
slice of the canonical analysis from Agent I.
"""
from typing import Optional
from agents.agent_i_aggregator import analyze_medicine
from agents.renderer import render_alternatives


def suggest_alternatives(product_name: str, patient_ctx: Optional[dict] = None,
                         analysis: Optional[dict] = None) -> str:
    if not product_name or not product_name.strip():
        return "<p>Please enter a valid medicine name for alternatives.</p>"
    if analysis is None:
        analysis, _g, _err = analyze_medicine(product_name, patient_ctx)
    return render_alternatives(analysis)
