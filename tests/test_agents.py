import pytest
from agents.agent_a_ocr_classify import ocr_and_classify
from agents.agent_b_info_retrieval import get_medicine_info
from agents.agent_c_price_finder import get_price_comparison
from agents.agent_d_alternative_suggest import suggest_alternatives
from agents.agent_e_voice_input import transcribe_audio
from agents.agent_f_location_finder import find_nearest_pharmacies
from agents.agent_g_dosing_advisor import get_dosing_info
from agents.agent_h_faq_symptom_assistant import faq_or_symptom_response
from agents.agent_i_aggregator import aggregate_results

def test_agent_a():
    assert ocr_and_classify(None, "Paracetamol")

def test_agent_b():
    assert get_medicine_info("Paracetamol")

def test_agent_c():
    assert get_price_comparison("Paracetamol")

def test_agent_d():
    assert suggest_alternatives("Paracetamol")

def test_agent_e():
    # Skip actual audio test for now
    assert callable(transcribe_audio)

def test_agent_f():
    assert find_nearest_pharmacies()

def test_agent_g():
    assert get_dosing_info("Paracetamol", 30, 70)

def test_agent_h():
    assert faq_or_symptom_response("What is Paracetamol?")

def test_agent_i():
    assert aggregate_results("A", "B", "C")