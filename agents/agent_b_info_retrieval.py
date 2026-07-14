"""Agent B - Information Retrieval.

Returns a rich, structured overview of the medicine. Consumes the canonical
analysis produced by the orchestrator (Agent I) and renders it as HTML cards.
Falls back to grounded data if no analysis is supplied.
"""
from typing import Optional
from agents.agent_i_aggregator import analyze_medicine
from agents.renderer import render_info


def get_medicine_info(product_name: str, patient_ctx: Optional[dict] = None,
                      analysis: Optional[dict] = None) -> str:
    if not product_name or not product_name.strip():
        return "<p>Please enter a valid medicine name.</p>"
    if analysis is None:
        analysis, _g, _err = analyze_medicine(product_name, patient_ctx)
    return render_info(analysis)
