"""Agent C - Price Finder.

Returns an HONEST, indicative price range for India (INR). No random numbers:
the range is LLM-derived and clearly labelled 'indicative'. Consumes a slice
of the canonical analysis from Agent I.
"""
from typing import Optional
from agents.agent_i_aggregator import analyze_medicine
from agents.renderer import render_price


def get_price_comparison(product_name: str, patient_ctx: Optional[dict] = None,
                         analysis: Optional[dict] = None) -> str:
    if not product_name or not product_name.strip():
        return "<p>Please enter a valid medicine name for pricing.</p>"
    if analysis is None:
        analysis, _g, _err = analyze_medicine(product_name, patient_ctx)
    return render_price(analysis)
