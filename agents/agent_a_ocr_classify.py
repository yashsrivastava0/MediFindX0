"""Agent A - Identification & Classification.

Resolves a canonical medicine name from three input modes:
  - Text  : normalize a typed/voice name (LLM, with raw fallback)
  - Image : read the medicine name off a photo of the pack/strip (free VLM)
  - URL   : robustly scrape a pharmacy page and extract the name (BS4 + LLM)

All paths return a clean medicine name string that feeds the rest of the
pipeline. Degrades gracefully when the LLM / VLM is unavailable.
"""
import re
from typing import Optional

import requests
from bs4 import BeautifulSoup

import config
from agents import llm_client

_UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                     "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"}


def identify_from_text(text: str) -> str:
    """Normalize a free-text medicine query to a clean name."""
    text = (text or "").strip()
    if not text:
        return ""
    if not config.has_openrouter():
        return _basic_clean(text)
    try:
        msg = [
            {"role": "system", "content": "Extract the single medicine/product name from the user's text. "
                                          "Return ONLY the clean generic or brand name (e.g. 'Crocin 650mg' -> 'Crocin'). "
                                          "No dosage, no packaging words, no explanation."},
            {"role": "user", "content": text},
        ]
        out = llm_client.chat(msg, temperature=0.0, max_tokens=40, use_cache=True)
        name = _basic_clean(out)
        return name or _basic_clean(text)
    except Exception:
        return _basic_clean(text)


def identify_from_image(image_path: str) -> str:
    """Use the free VLM to read the medicine name from a photo of the pack."""
    if not image_path:
        return ""
    if not config.has_openrouter():
        return ""
    instruction = (
        "This is a photo of a medicine strip, bottle, or box. Read the printed text and "
        "identify the medicine/product name. Return ONLY the medicine name (brand or generic), "
        "with no dosage form, no strength, and no extra words. If you cannot read it, return 'UNKNOWN'."
    )
    try:
        out = llm_client.vision_describe(image_path, instruction, max_tokens=40)
        name = _basic_clean(out)
        if name.upper() == "UNKNOWN" or not name:
            return ""
        return name
    except Exception:
        return ""


def identify_from_url(url: str) -> str:
    """Scrape a pharmacy/product URL and extract the medicine name."""
    if not url or not url.strip():
        return ""
    url = url.strip()
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    try:
        resp = requests.get(url, headers=_UA, timeout=12)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        # 1) OpenGraph / meta title (most reliable across pharmacy sites)
        candidates = []
        og = soup.find("meta", property="og:title")
        if og and og.get("content"):
            candidates.append(og["content"].strip())
        if soup.title and soup.title.string:
            candidates.append(soup.title.string.strip())
        for sel in ["h1", ".product-title", "[class*=ProductTitle]",
                    "[class*=drug-name]", "[class*=medicine-name]", "h2"]:
            for el in soup.select(sel):
                t = el.get_text(strip=True)
                if t and 3 < len(t) < 120:
                    candidates.append(t)
        # Strip site suffixes like " | 1mg" / "- Netmeds"
        joined = " | ".join(candidates)
        if not joined:
            return ""

        if config.has_openrouter():
            try:
                msg = [
                    {"role": "system", "content": "From the page text, extract the single medicine/product name. "
                                                  "Return ONLY the name (brand or generic), no site name, no dosage form, "
                                                  "no extra words."},
                    {"role": "user", "content": joined[:1500]},
                ]
                out = llm_client.chat(msg, temperature=0.0, max_tokens=40, use_cache=True)
                name = _basic_clean(out)
                if name:
                    return name
            except Exception:
                pass
        # Fallback: heuristic cleanup of the first candidate
        return _clean_title(candidates[0])
    except Exception:
        return ""


def _basic_clean(s: str) -> str:
    s = (s or "").strip().strip('"').strip("'").strip(".")
    # Drop common dosage/form tail words for a cleaner name
    s = re.sub(r"\b\d+\s?(?:mg|mcg|ml|gm|g|iu|tablets?|capsules?|syrup|injection)\b.*$", "", s, flags=re.I)
    # Drop a trailing bare strength number (e.g. "Paracetamol 500" -> "Paracetamol")
    s = re.sub(r"\s+\d{1,4}\s*$", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s[:60]


def _clean_title(t: str) -> str:
    t = re.split(r"\s*[|\-\u2013\u2014]\s*", t)[0]  # drop " | 1mg" etc.
    return _basic_clean(t)


# ---- Public API (kept for app.py compatibility) ----
def identify(text: Optional[str] = None, image_path: Optional[str] = None,
             url: Optional[str] = None) -> str:
    """Resolve a medicine name from whichever input is provided."""
    if image_path:
        n = identify_from_image(image_path)
        if n:
            return n
    if url:
        n = identify_from_url(url)
        if n:
            return n
    if text:
        n = identify_from_text(text)
        if n:
            return n
    return ""


def scrape_medicine_from_url(url: str) -> str:
    """Compatibility wrapper: returns a short status string + extracted name."""
    name = identify_from_url(url)
    if name:
        return f"Extracted Medicine Name: {name}"
    return ("No medicine name detected from the URL. "
            "Try typing the medicine name directly or uploading a photo.")


def ocr_and_classify(image_path, manual_text=None):
    """Compatibility wrapper for legacy callers/tests."""
    return identify(image_path=image_path, text=manual_text) or "Could not identify medicine from image."
