"""Keyless-safe tests for MediFindX core modules.

Tests the renderer, schemas, identification, and grounded fallback paths.
LLM/grounding network calls are mocked where needed so tests run on CI/HF.
"""
import os
import pytest
from unittest import mock

from core.schemas import normalize_analysis, EMPTY
from core.renderer import render_report, progress_html, stat_cards
from core.identify import _basic_clean, from_text, identify
from core.analyze import analyze, _grounded
from core.pharmacy import find_nearest_pharmacies
from core.pdf import generate_pdf
from core.chat import ask

MOCK = {
    "medicine": {"name": "Paracetamol", "canonical_name": "Acetaminophen",
                 "active_ingredient": "Acetaminophen", "drug_class": "Analgesic",
                 "type": "OTC", "pregnancy_category": "B", "controlled": False,
                 "confidence": "high", "form": "Tablet"},
    "overview": "A pain reliever and fever reducer.",
    "uses": ["Headache", "Fever"],
    "mechanism": "Blocks prostaglandins.",
    "dosage": {"adult": "500-1000mg every 4-6h", "pediatric": "10-15mg/kg",
               "max_daily": "4000mg", "personalized": "For 70kg adult: 1000mg",
               "notes": ["Take with food"]},
    "side_effects": {"common": ["Nausea"], "serious": ["Liver damage"]},
    "precautions": ["Avoid alcohol"],
    "interactions": [{"drug": "Warfarin", "severity": "moderate", "note": "Bleeding risk"}],
    "alternatives": [{"name": "Ibuprofen", "type": "Therapeutic",
                      "rationale": "Different mechanism", "savings": "20-40%",
                      "considerations": "Stomach risk"}],
    "price": {"currency": "INR", "range": "Rs45-Rs120", "note": "Indicative",
              "sources": ["1mg", "Netmeds"]},
    "red_flags": ["Yellowing of skin"],
    "storage": "Below 25C",
    "disclaimer": "Educational only.",
}


def test_normalize_fills_missing():
    d = normalize_analysis({"medicine": {"name": "X"}})
    assert set(d.keys()) == set(EMPTY.keys())
    assert d["medicine"]["name"] == "X"
    assert d["medicine"]["confidence"] == "low"


def test_normalize_coerces():
    d = normalize_analysis({"uses": "Headache", "side_effects": "Nausea"})
    assert d["uses"] == ["Headache"]
    assert d["side_effects"]["common"] == ["Nausea"]


def test_render_report():
    html = render_report(MOCK)
    assert "mfx-hero" in html
    assert "mfx-stat" in html
    assert "Paracetamol" in html


def test_stat_cards():
    html = stat_cards(normalize_analysis(MOCK))
    assert "Dosage" in html
    assert "Alternatives" in html


def test_progress_html():
    html = progress_html(2)
    assert "Ground" in html
    assert "active" in html


def test_pdf(tmp_path):
    path = generate_pdf(MOCK, str(tmp_path / "r.pdf"))
    assert os.path.exists(path)
    assert os.path.getsize(path) > 200


def test_basic_clean():
    assert _basic_clean("Crocin 650mg Tablet").lower() == "crocin"
    assert _basic_clean("Paracetamol 500").lower() == "paracetamol"


def test_identify_empty():
    assert identify(text="", image_path=None, url=None) == ""


def test_grounded_only():
    g = {"rxnorm": {"canonical": "Acetaminophen", "rxcui": "161"},
         "openfda": {"active_ingredient": "Acetaminophen", "dosage": "500mg",
                     "warnings": ["Liver"], "purpose": "Pain reliever"},
         "wikipedia": "Analgesic.", "sources_found": True}
    d = _grounded("paracetamol", g)
    assert d["medicine"]["name"] == "paracetamol"
    assert d["dosage"]["adult"] == "500mg"


def test_analyze_empty():
    a, g, err = analyze("")
    assert "enter" in err.lower()


def test_analyze_grounded_fallback(monkeypatch):
    monkeypatch.setattr("core.analyze.gather_grounding",
                        lambda n: {"rxnorm": {"canonical": "A", "rxcui": "161"},
                                   "openfda": {"active_ingredient": "", "dosage": "",
                                               "warnings": [], "purpose": ""},
                                   "wikipedia": "Summary.", "sources_found": True})
    a, g, err = analyze("paracetamol")
    assert a["medicine"]["name"].lower() == "paracetamol"
    assert a["overview"]


def test_pharmacy():
    out = find_nearest_pharmacies("New Delhi", "Connaught Place")
    assert isinstance(out, str) and len(out) > 50


def test_chat_empty():
    r = ask("")
    assert isinstance(r, str) and r
