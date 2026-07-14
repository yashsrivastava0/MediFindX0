"""Canonical JSON schema + normalization for the medicine analysis.

The LLM is asked to return a rich JSON object. Free models sometimes drop keys
or return slightly wrong shapes, so `normalize_analysis()` guarantees the
renderer always receives a complete, predictable structure.
"""
from copy import deepcopy

EMPTY = {
    "medicine": {
        "name": "", "canonical_name": "", "active_ingredient": "",
        "drug_class": "", "form": "", "type": "",
        "pregnancy_category": "", "controlled": False, "confidence": "low",
    },
    "overview": "",
    "uses": [],
    "mechanism": "",
    "dosage": {
        "adult": "", "pediatric": "", "max_daily": "",
        "personalized": "", "notes": [],
    },
    "side_effects": {"common": [], "serious": []},
    "precautions": [],
    "interactions": [],
    "alternatives": [],
    "price": {"currency": "INR", "range": "", "note": "", "sources": []},
    "red_flags": [],
    "storage": "",
    "disclaimer": "",
}


def _as_list(v):
    if isinstance(v, list):
        return v
    if isinstance(v, str) and v.strip():
        return [v.strip()]
    return []


def _as_str(v):
    if v is None:
        return ""
    return str(v).strip()


def normalize_analysis(raw) -> dict:
    """Coerce an arbitrary LLM output into the canonical schema."""
    out = deepcopy(EMPTY)
    if not isinstance(raw, dict):
        return out

    med = raw.get("medicine") or {}
    if isinstance(med, dict):
        m = out["medicine"]
        m["name"] = _as_str(med.get("name"))
        m["canonical_name"] = _as_str(med.get("canonical_name"))
        m["active_ingredient"] = _as_str(med.get("active_ingredient"))
        m["drug_class"] = _as_str(med.get("drug_class"))
        m["form"] = _as_str(med.get("form"))
        m["type"] = _as_str(med.get("type")) or "OTC"
        m["pregnancy_category"] = _as_str(med.get("pregnancy_category"))
        m["controlled"] = bool(med.get("controlled", False))
        conf = _as_str(med.get("confidence")).lower()
        m["confidence"] = conf if conf in ("high", "medium", "low") else "low"

    out["overview"] = _as_str(raw.get("overview"))
    out["uses"] = _as_list(raw.get("uses"))
    out["mechanism"] = _as_str(raw.get("mechanism"))

    dos = raw.get("dosage") or {}
    if isinstance(dos, dict):
        d = out["dosage"]
        d["adult"] = _as_str(dos.get("adult"))
        d["pediatric"] = _as_str(dos.get("pediatric"))
        d["max_daily"] = _as_str(dos.get("max_daily"))
        d["personalized"] = _as_str(dos.get("personalized"))
        d["notes"] = _as_list(dos.get("notes"))
    elif isinstance(dos, str):
        out["dosage"]["adult"] = dos

    se = raw.get("side_effects") or {}
    if isinstance(se, dict):
        out["side_effects"]["common"] = _as_list(se.get("common"))
        out["side_effects"]["serious"] = _as_list(se.get("serious"))
    else:
        out["side_effects"]["common"] = _as_list(se)

    out["precautions"] = _as_list(raw.get("precautions"))

    inter = raw.get("interactions") or []
    if isinstance(inter, list):
        out["interactions"] = [
            {
                "drug": _as_str(i.get("drug")) if isinstance(i, dict) else _as_str(i),
                "severity": (_as_str(i.get("severity")).lower()
                             if isinstance(i, dict) and _as_str(i.get("severity")).lower()
                             in ("mild", "moderate", "severe") else "moderate"),
                "note": _as_str(i.get("note")) if isinstance(i, dict) else "",
            }
            for i in inter
        ]

    alts = raw.get("alternatives") or []
    if isinstance(alts, list):
        out["alternatives"] = [
            {
                "name": _as_str(a.get("name")) if isinstance(a, dict) else _as_str(a),
                "type": _as_str(a.get("type")) if isinstance(a, dict) else "",
                "rationale": _as_str(a.get("rationale")) if isinstance(a, dict) else "",
                "savings": _as_str(a.get("savings")) if isinstance(a, dict) else "",
                "considerations": _as_str(a.get("considerations")) if isinstance(a, dict) else "",
            }
            for a in alts
        ]

    pr = raw.get("price") or {}
    if isinstance(pr, dict):
        out["price"]["currency"] = _as_str(pr.get("currency")) or "INR"
        out["price"]["range"] = _as_str(pr.get("range"))
        out["price"]["note"] = _as_str(pr.get("note"))
        out["price"]["sources"] = _as_list(pr.get("sources"))

    out["red_flags"] = _as_list(raw.get("red_flags"))
    out["storage"] = _as_str(raw.get("storage"))
    out["disclaimer"] = _as_str(raw.get("disclaimer"))
    return out
