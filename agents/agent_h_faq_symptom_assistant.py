"""Agent H - FAQ & Symptom Assistant (conversational).

A streaming chat assistant with light memory and red-flag triage. References
the currently analyzed medicine when relevant. Always reinforces the
educational disclaimer.
"""
from typing import List, Optional

import config
from agents import llm_client
from agents.prompts import chat_prompt


def faq_or_symptom_response(query: str, history: Optional[List[dict]] = None,
                            current_medicine: str = "") -> str:
    """Non-streaming response (kept for backward compatibility)."""
    if not query or not query.strip():
        return "Please ask a question or describe your symptoms."
    if not config.has_openrouter():
        return ("I need an OpenRouter API key to answer questions. "
                "For now, please consult a healthcare professional for medical advice.")
    msgs = chat_prompt(query, history or [], current_medicine)
    try:
        return llm_client.chat(msgs, temperature=0.4, max_tokens=700, use_cache=False)
    except Exception as e:
        return f"I couldn't process that right now ({str(e)[:80]}). Please consult a doctor."


def chat_stream_response(query: str, history: Optional[List[dict]] = None,
                         current_medicine: str = ""):
    """Streaming generator for the chat UI."""
    if not query or not query.strip():
        yield "Please ask a question or describe your symptoms."
        return
    if not config.has_openrouter():
        yield ("I need an OpenRouter API key (set as a Hugging Face Space Secret) to answer. "
               "Please consult a healthcare professional for medical advice.")
        return
    msgs = chat_prompt(query, history or [], current_medicine)
    try:
        yield from llm_client.chat_stream(msgs, temperature=0.4, max_tokens=700)
    except Exception as e:
        yield f"I couldn't process that right now ({str(e)[:80]}). Please consult a doctor."
