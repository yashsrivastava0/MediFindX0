"""Streaming chat assistant with red-flag triage. Multi-provider via core.llm."""
from typing import List

from core.llm import chat_stream, chat

CHAT_SYSTEM = (
    "You are MediFindX, a friendly pharmacist assistant for educational use. "
    "Answer medical/medicine questions clearly and safely in plain language. "
    "Be concise. Always remind this is not medical advice — consult a doctor "
    "for serious concerns. If a message suggests an emergency (chest pain, "
    "difficulty breathing, severe bleeding, overdose, suicidal), respond "
    "immediately with an EMERGENCY warning telling them to call their local "
    "emergency number. Reference the currently analyzed medicine when relevant. "
    "Keep answers short unless detail is essential."
)


def ask(query: str, history: List[dict] = None,
        current_medicine: str = "") -> str:
    """Non-streaming chat response."""
    if not query or not query.strip():
        return "Please ask a question or describe your symptoms."
    msgs = [{"role": "system", "content": CHAT_SYSTEM}]
    if current_medicine:
        msgs.append({"role": "system", "content": f"Current medicine: {current_medicine}."})
    for h in (history or [])[-10:]:
        if h.get("role") in ("user", "assistant") and h.get("content"):
            msgs.append(h)
    msgs.append({"role": "user", "content": query})
    try:
        return chat(msgs, temperature=0.4, max_tokens=600, use_cache=False)
    except Exception as e:
        return f"Cannot respond right now ({str(e)[:80]}). Please consult a doctor."


def ask_stream(query: str, history: List[dict] = None,
               current_medicine: str = ""):
    """Streaming generator for Gradio chatbot."""
    if not query or not query.strip():
        yield "Please ask a question or describe your symptoms."
        return
    msgs = [{"role": "system", "content": CHAT_SYSTEM}]
    if current_medicine:
        msgs.append({"role": "system", "content": f"Current medicine: {current_medicine}."})
    for h in (history or [])[-10:]:
        if h.get("role") in ("user", "assistant") and h.get("content"):
            msgs.append(h)
    msgs.append({"role": "user", "content": query})
    try:
        yield from chat_stream(msgs, temperature=0.4, max_tokens=600)
    except Exception as e:
        yield f"Cannot respond right now ({str(e)[:80]}). Please consult a doctor."
