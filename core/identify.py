"""Medicine identification — one function per input mode.

Text → LLM normalizes; Image → Gemini multimodal vision; URL → scrape + LLM;
Voice → Groq Whisper (or browser Web Speech handled in UI).
"""
import re
from typing import Optional

import requests
from bs4 import BeautifulSoup

import config
from core.llm import chat, vision_describe

_UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36"}


def from_text(text: str) -> str:
    """Normalize free-text to a clean medicine name using LLM."""
    text = (text or "").strip()
    if not text:
        return ""
    if not config.has_any_llm():
        return _basic_clean(text)
    try:
        msg = [
            {"role": "system", "content": "Extract the single medicine/product name. Return ONLY the clean generic or brand name, no dose, no packaging words, no explanation. Example: 'Crocin 650mg' -> 'Crocin'."},
            {"role": "user", "content": text},
        ]
        out = chat(msg, temperature=0.0, max_tokens=30, use_cache=True)
        name = _basic_clean(out)
        return name or _basic_clean(text)
    except Exception:
        return _basic_clean(text)


def from_image(image_path: str) -> str:
    """Read a medicine name from a photo using Gemini multimodal vision."""
    if not image_path or not config.has_gemini():
        return ""
    instruction = (
        "This is a photo of a medicine strip, bottle, or box. Read the printed text "
        "and identify ONLY the medicine name (brand or generic). No dosage, no strength, "
        "no extra words. If you cannot read it, say 'UNKNOWN'."
    )
    try:
        out = vision_describe(image_path, instruction, max_tokens=40)
        name = _basic_clean(out)
        return "" if name.upper() == "UNKNOWN" or not name else name
    except Exception:
        return ""


def from_url(url: str) -> str:
    """Scrape a pharmacy/product page and extract the medicine name."""
    if not url or not url.strip():
        return ""
    url = url.strip()
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    try:
        resp = requests.get(url, headers=_UA, timeout=12)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        candidates = []
        og = soup.find("meta", property="og:title")
        if og and og.get("content"):
            candidates.append(og["content"].strip())
        if soup.title and soup.title.string:
            candidates.append(soup.title.string.strip())
        for sel in ["h1", ".product-title", "[class*=ProductTitle]", "[class*=drug-name]", "h2"]:
            for el in soup.select(sel):
                t = el.get_text(strip=True)
                if t and 3 < len(t) < 120:
                    candidates.append(t)
        joined = " | ".join(candidates)
        if not joined:
            return ""
        if config.has_any_llm():
            try:
                msg = [
                    {"role": "system", "content": "From page text, extract the single medicine/product name. Return ONLY the name."},
                    {"role": "user", "content": joined[:1500]},
                ]
                out = chat(msg, temperature=0.0, max_tokens=30, use_cache=True)
                name = _basic_clean(out)
                if name:
                    return name
            except Exception:
                pass
        return _clean_title(candidates[0])
    except Exception:
        return ""


def _basic_clean(s: str) -> str:
    s = (s or "").strip().strip('"').strip("'").strip(".")
    s = re.sub(r"\b\d+\s?(?:mg|mcg|ml|gm|g|iu|tablets?|capsules?|syrup|injection)\b.*$", "", s, flags=re.I)
    s = re.sub(r"\s+\d{1,4}\s*$", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s[:60]


def _clean_title(t: str) -> str:
    t = re.split(r"\s*[|\-\u2013\u2014]\s*", t)[0]
    return _basic_clean(t)


# ---- unified entry ----
def identify(text: Optional[str] = None, image_path: Optional[str] = None,
             url: Optional[str] = None, audio_text: Optional[str] = None) -> str:
    for val in [text, image_path, url, audio_text]:
        if val:
            if val == image_path:
                n = from_image(image_path)
            elif val == url:
                n = from_url(url)
            else:
                n = from_text(str(val))
            if n:
                return n
    return ""
