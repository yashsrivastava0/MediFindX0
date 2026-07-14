"""Grounding layer: fetches authoritative medical facts from keyless public APIs.

Sources (all free, no key required):
  - RxNorm (rxnav.nlm.nih.gov)  : canonical drug names, ingredients, drug class
  - openFDA  (api.fda.gov)      : official US FDA drug labels (uses US names)
  - Wikipedia (en.wikipedia.org): plain-language overviews

The LLM is never the sole source of truth: facts from these APIs are injected
into the prompt as "verified sources" so the model synthesizes instead of
hallucinates. Every function degrades gracefully (returns "" on failure).
"""
import json
import urllib.parse
import urllib.request
from typing import Dict, List

import requests
from bs4 import BeautifulSoup

_TIMEOUT = 12
_UA = {"User-Agent": "MediFindX/1.0 (educational demo; contact: dev@medifindx.app)"}

# Common IN -> US name aliases (openFDA uses US generic names)
_US_ALIASES = {
    "paracetamol": "acetaminophen",
    "paracetamol": "acetaminophen",
    "crocin": "acetaminophen",
    "dolo": "acetaminophen",
    "calpol": "acetaminophen",
    "metformin": "metformin",
    "amoxicillin": "amoxicillin",
    "azithromycin": "azithromycin",
    "ibuprofen": "ibuprofen",
    "brufen": "ibuprofen",
    "aspirin": "aspirin",
    "disprin": "aspirin",
    "omeprazole": "omeprazole",
    "pantoprazole": "pantoprazole",
    "atorvastatin": "atorvastatin",
    "amlodipine": "amlodipine",
}


def _to_us_name(name: str) -> str:
    n = (name or "").strip().lower()
    return _US_ALIASES.get(n, n)


# ------------------------------------------------------------------ RxNorm
def rxnorm_lookup(name: str) -> Dict:
    """Return the ingredient RxCUI (a stable drug identifier) from RxNorm.

    Uses the simple rxcui.json endpoint which resolves the active ingredient
    directly (e.g. paracetamol -> RxCUI 161 = acetaminophen).
    """
    out: Dict = {"name": name, "rxcui": "", "canonical": ""}
    try:
        us = _to_us_name(name)
        q = urllib.parse.quote(us)
        url = f"https://rxnav.nlm.nih.gov/REST/rxcui.json?name={q}"
        req = urllib.request.Request(url, headers=_UA)
        data = json.load(urllib.request.urlopen(req, timeout=_TIMEOUT))
        ids = data.get("idGroup", {}).get("rxnormId") or []
        if ids:
            out["rxcui"] = ids[0]
            # Resolve the canonical name from the RxCUI
            try:
                url2 = f"https://rxnav.nlm.nih.gov/REST/rxcui/{ids[0]}/allProperties.json?prop=Preferred%20Name"
                req2 = urllib.request.Request(url2, headers=_UA)
                d2 = json.load(urllib.request.urlopen(req2, timeout=_TIMEOUT))
                props = (d2.get("propConceptGroup") or {}).get("propConcept", [])
                for p in props:
                    if p.get("propName") == "Preferred Name":
                        out["canonical"] = p.get("propValue", "")
                        break
            except Exception:
                pass
    except Exception:
        pass
    return out


# ------------------------------------------------------------------ openFDA
def openfda_lookup(name: str) -> Dict:
    """Return official FDA label excerpts for the drug (uses US generic name)."""
    out: Dict = {"available": False, "brand_names": [], "purpose": "", "indications": "",
                 "warnings": [], "dosage": "", "active_ingredient": ""}
    try:
        us = _to_us_name(name)
        q = urllib.parse.quote(us)
        url = (f"https://api.fda.gov/drug/label.json?search=openfda.generic_name:{q}"
               f"+openfda.brand_name:{q}&limit=1")
        req = urllib.request.Request(url, headers=_UA)
        data = json.load(urllib.request.urlopen(req, timeout=_TIMEOUT))
        results = data.get("results", [])
        if not results:
            return out
        r = results[0]
        ofda = r.get("openfda", {}) or {}
        out["available"] = True
        out["brand_names"] = (ofda.get("brand_name") or [])[:5]
        out["active_ingredient"] = ", ".join((r.get("active_ingredient") or [])[:2])
        out["purpose"] = " ".join((r.get("purpose") or [])[:2])[:400]
        out["indications"] = " ".join((r.get("indications_and_usage") or [])[:1])[:900]
        out["warnings"] = (r.get("warnings") or [])[:3]
        out["dosage"] = " ".join((r.get("dosage_and_administration") or [])[:1])[:700]
    except Exception:
        pass
    return out


# ------------------------------------------------------------------ Wikipedia
def wikipedia_lookup(name: str) -> str:
    """Return a plain-language Wikipedia summary (first ~600 chars)."""
    try:
        q = urllib.parse.quote(name.replace(" ", "_"))
        url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{q}"
        req = urllib.request.Request(url, headers=_UA)
        data = json.load(urllib.request.urlopen(req, timeout=_TIMEOUT))
        extract = data.get("extract", "")
        if extract:
            return extract[:700]
    except Exception:
        pass
    # Fallback: scrape the first paragraph
    try:
        url = f"https://en.wikipedia.org/wiki/{urllib.parse.quote(name.replace(' ', '_'))}"
        resp = requests.get(url, headers=_UA, timeout=_TIMEOUT)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.text, "html.parser")
            for p in soup.find_all("p"):
                t = p.get_text(strip=True)
                if len(t) > 60:
                    return t[:700]
    except Exception:
        pass
    return ""


# ------------------------------------------------------------------ Aggregator
def gather_grounding(name: str) -> Dict:
    """Collect facts from all sources into one dict for prompt injection."""
    rx = rxnorm_lookup(name)
    fda = openfda_lookup(name)
    wiki = wikipedia_lookup(name)
    return {
        "query": name,
        "rxnorm": rx,
        "openfda": fda,
        "wikipedia": wiki,
        "sources_found": bool(rx["rxcui"] or fda["available"] or wiki),
    }


def grounding_as_text(g: Dict) -> str:
    """Render grounding facts as a compact text block for the LLM prompt."""
    parts: List[str] = []
    rx, fda, wiki = g.get("rxnorm", {}), g.get("openfda", {}), g.get("wikipedia", "")
    if rx.get("rxcui"):
        parts.append(f"[RxNorm] Ingredient RxCUI: {rx.get('rxcui')}"
                     + (f" (canonical: {rx.get('canonical')})." if rx.get("canonical") else "."))
    if fda.get("available"):
        parts.append(f"[openFDA] Active ingredient: {fda.get('active_ingredient') or 'n/a'}. "
                     f"Brands: {', '.join(fda.get('brand_names') or []) or 'n/a'}. "
                     f"Purpose: {fda.get('purpose') or 'n/a'}.")
        if fda.get("indications"):
            parts.append(f"[openFDA] Indications: {fda['indications']}")
        if fda.get("dosage"):
            parts.append(f"[openFDA] Dosage (official): {fda['dosage']}")
        if fda.get("warnings"):
            parts.append(f"[openFDA] Warnings: {' '.join(fda['warnings'])[:600]}")
    if wiki:
        parts.append(f"[Wikipedia] {wiki}")
    if not parts:
        parts.append("[Grounding] No authoritative source matched this name; "
                     "rely on general pharmacology knowledge and mark confidence LOW.")
    return "\n".join(parts)
