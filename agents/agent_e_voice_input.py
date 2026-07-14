"""Agent E - Voice Input.

Strategy (all free):
  1. If GROQ_API_KEY is set  -> Groq's free, fast Whisper (server-side).
  2. Otherwise               -> browser Web Speech API (handled in the UI via
                                a small JS mic widget; this function then only
                                runs when a server-side path is available).
  3. If neither works        -> clear guidance to type instead.

Groq's API is OpenAI-compatible (/openai/v1/audio/transcriptions).
"""
import os

import config
import requests


def transcribe_audio(audio_path: str) -> str:
    """Transcribe an audio file to text. Returns clean text or guidance."""
    if not audio_path or not os.path.exists(audio_path):
        return ("No audio provided. Use the microphone, or just type the medicine name "
                "if voice isn't available on your device.")

    if not config.has_groq():
        return ("Voice transcription needs a GROQ_API_KEY (free, from console.groq.com/keys) "
                "set as a Space Secret. Without it, please type the medicine name instead, "
                "or use the in-browser mic if available.")

    try:
        return _groq_transcribe(audio_path)
    except Exception as e:
        return f"Voice transcription failed ({str(e)[:80]}). Please type the medicine name instead."


def _groq_transcribe(audio_path: str) -> str:
    url = "https://api.groq.com/openai/v1/audio/transcriptions"
    headers = {"Authorization": f"Bearer {config.GROQ_API_KEY}"}
    model = "whisper-large-v3"
    with open(audio_path, "rb") as f:
        files = {"file": (os.path.basename(audio_path), f)}
        data = {"model": model, "response_format": "text"}
        resp = requests.post(url, headers=headers, files=files, data=data, timeout=60)
    if resp.status_code != 200:
        raise RuntimeError(f"Groq HTTP {resp.status_code}: {resp.text[:120]}")
    text = (resp.text or "").strip().strip('"').strip("'")
    if not text:
        return "No speech detected. Please try again or type the medicine name."
    return text


def groq_available() -> bool:
    return config.has_groq()
