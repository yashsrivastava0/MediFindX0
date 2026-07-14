"""Central configuration for MediFindX.

Secrets via .env → Hugging Face Space Secrets.
Multi-provider strategy: Gemini primary (generous free tier: 15 RPM),
OpenRouter fallback. Circuit breaker prevents rate-limit exhaustion.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# ---- Secrets ----
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "").strip()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()

# ---- Gemini (primary provider, generous free tier) ----
GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai"
GEMINI_MODEL = os.getenv("MEDIFINDX_GEMINI_MODEL", "gemini-3.5-flash").strip()

# ---- OpenRouter (fallback provider) ----
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1/chat/completions"
OR_MODEL = os.getenv("MEDIFINDX_LLM_MODEL", "google/gemma-4-26b-a4b-it:free").strip()
OR_FALLBACKS = [
    or_fb.strip() for or_fb in os.getenv(
        "MEDIFINDX_LLM_FALLBACKS",
        "nvidia/nemotron-3-nano-30b-a3b:free,"
        "nvidia/nemotron-3-super-120b-a12b:free,"
        "nvidia/nemotron-3-ultra-550b-a55b:free"
    ).split(",") if or_fb.strip()
]

# ---- Region / currency ----
REGION = os.getenv("MEDIFINDX_REGION", "IN").strip().upper()
CURRENCY = os.getenv("MEDIFINDX_CURRENCY", "INR").strip().upper()
CURRENCY_SYMBOL = {"INR": "\u20b9", "USD": "$", "EUR": "\u20ac", "GBP": "\u00a3"}.get(CURRENCY, "")

# ---- Request tuning ----
REQUEST_TIMEOUT = 60
MAX_RETRIES = 3
RETRY_BACKOFF = 1.5
CACHE_TTL = 60 * 60 * 6
CIRCUIT_BREAKER_TIMEOUT = 60   # seconds a provider is disabled after 3x 429

# ---- Guardrails ----
DISCLAIMER = (
    "This information is for educational purposes only and is not a substitute for "
    "professional medical advice. Always consult a qualified healthcare provider or "
    "pharmacist before taking, changing, or stopping any medication. In an emergency, "
    "call your local emergency number immediately."
)


def has_openrouter() -> bool:
    return bool(OPENROUTER_API_KEY) and not OPENROUTER_API_KEY.startswith("sk-or-v1-xxx")


def has_gemini() -> bool:
    return bool(GEMINI_API_KEY) and len(GEMINI_API_KEY) > 8


def has_groq() -> bool:
    return bool(GROQ_API_KEY) and GROQ_API_KEY.strip() != ""


def has_any_llm() -> bool:
    return has_gemini() or has_openrouter()
