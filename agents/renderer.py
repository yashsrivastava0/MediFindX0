"""Renders the normalized analysis JSON into polished HTML cards.

This is the user-facing showcase: the output is the hero. Every section is a
styled, color-coded card. CSS is inline so it works inside Gradio `gr.HTML`
blocks on Hugging Face Spaces without external assets.
"""
import html
from agents.schemas import normalize_analysis

# ---- Shared CSS (medical teal + clean cards) ----
_BASE_CSS = """
<style>
  .mfx-root{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Arial,sans-serif;color:#1f2a37;line-height:1.6;}
  .mfx-root *{box-sizing:border-box;}
  .mfx-card{background:#fff;border:1px solid #e5e7eb;border-radius:14px;padding:16px 18px;margin:14px 0;box-shadow:0 1px 3px rgba(16,24,40,.06);}
  .mfx-card h3{margin:0 0 10px;font-size:15px;letter-spacing:.02em;color:#0f766e;display:flex;align-items:center;gap:8px;text-transform:uppercase;}
  .mfx-grid{display:grid;grid-template-columns:1fr 1fr;gap:14px;}
  @media(max-width:640px){.mfx-grid{grid-template-columns:1fr;}}
  .mfx-hero{background:linear-gradient(135deg,#0d9488,#0369a1);color:#fff;border:none;padding:20px 22px;border-radius:16px;box-shadow:0 8px 24px rgba(13,148,136,.25);}
  .mfx-hero h2{margin:0 0 6px;font-size:22px;}
  .mfx-hero .sub{opacity:.92;font-size:14px;}
  .mfx-badges{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px;}
  .mfx-badge{background:rgba(255,255,255,.18);border:1px solid rgba(255,255,255,.3);border-radius:999px;padding:4px 12px;font-size:12px;font-weight:600;}
  .mfx-badge.dark{background:rgba(0,0,0,.18);border-color:rgba(0,0,0,.2);}
  .mfx-pill{display:inline-block;padding:2px 9px;border-radius:6px;font-size:12px;font-weight:600;margin:2px 4px 2px 0;}
  .mfx-pill.otc{background:#dcfce7;color:#166534;}
  .mfx-pill.rx{background:#fee2e2;color:#991b1b;}
  .mfx-pill.warn{background:#fef3c7;color:#92400e;}
  .mfx-pill.info{background:#dbeafe;color:#1e40af;}
  .mfx-pill.sev-mild{background:#dcfce7;color:#166534;}
  .mfx-pill.sev-mod{background:#fef3c7;color:#92400e;}
  .mfx-pill.sev-severe{background:#fee2e2;color:#991b1b;}
  .mfx-conf{font-size:12px;font-weight:700;padding:3px 10px;border-radius:999px;}
  .mfx-conf.high{background:#dcfce7;color:#166534;}
  .mfx-conf.medium{background:#fef3c7;color:#92400e;}
  .mfx-conf.low{background:#fee2e2;color:#991b1b;}
  .mfx-list{margin:6px 0;padding-left:18px;}
  .mfx-list li{margin:4px 0;}
  .mfx-para{margin:6px 0;color:#374151;}
  .mfx-alert{background:#fef2f2;border:1px solid #fecaca;border-left:5px solid #dc2626;border-radius:10px;padding:12px 14px;margin:14px 0;color:#7f1d1d;}
  .mfx-alert strong{color:#991b1b;}
  .mfx-alert ul{margin:6px 0 0;padding-left:18px;}
  .mfx-table{width:100%;border-collapse:collapse;margin:8px 0;font-size:13px;}
  .mfx-table th{background:#f0fdfa;color:#0f766e;text-align:left;padding:8px 10px;border-bottom:2px solid #ccfbf1;font-size:12px;text-transform:uppercase;}
  .mfx-table td{padding:8px 10px;border-bottom:1px solid #f1f5f9;vertical-align:top;}
  .mfx-table tr:last-child td{border-bottom:none;}
  .mfx-sources{font-size:12px;color:#6b7280;margin-top:10px;border-top:1px dashed #e5e7eb;padding-top:8px;}
  .mfx-disc{font-size:12px;color:#6b7280;background:#f9fafb;border-radius:8px;padding:10px 12px;margin-top:12px;border:1px solid #f3f4f6;}
  .mfx-section-title{font-weight:700;color:#0f766e;margin:2px 0 4px;font-size:13px;}
  .mfx-muted{color:#6b7280;font-size:13px;}
</style>
"""


def _esc(s) -> str:
    return html.escape(str(s or ""))


def _list(items) -> str:
    if not items:
        return '<p class="mfx-muted">Not available.</p>'
    return "<ul class=\"mfx-list\">" + "".join(f"<li>{_esc(i)}</li>" for i in items) + "</ul>"


# ---- Hero / header card ----
def hero_card(d: dict) -> str:
    m = d["medicine"]
    name = m["name"] or m["canonical_name"] or "Unknown medicine"
    sub_parts = [x for x in [m["canonical_name"], m["active_ingredient"],
                             m["drug_class"]] if x]
    sub = " \u2022 ".join(sub_parts) if sub_parts else ""
    type_pill = "otc" if m["type"].upper().startswith("OTC") else "rx"
    badges = []
    if m["drug_class"]:
        badges.append(f'<span class="mfx-badge">{_esc(m["drug_class"])}</span>')
    if m["pregnancy_category"]:
        badges.append(f'<span class="mfx-badge dark">Pregnancy: {_esc(m["pregnancy_category"])}</span>')
    if m["controlled"]:
        badges.append('<span class="mfx-badge dark">Controlled</span>')
    if m["form"]:
        badges.append(f'<span class="mfx-badge">{_esc(m["form"])}</span>')
    return (
        f'<div class="mfx-card mfx-hero">'
        f'<h2>{_esc(name)}</h2>'
        f'<div class="sub">{_esc(sub)}</div>'
        f'<div class="mfx-badges">'
        f'<span class="mfx-pill {type_pill}">{_esc(m["type"])}</span>'
        f'<span class="mfx-conf {m["confidence"]}">Confidence: {m["confidence"].title()}</span>'
        f'{"".join(badges)}'
        f'</div></div>'
    )


def overview_card(d: dict) -> str:
    if not d["overview"] and not d["uses"] and not d["mechanism"]:
        return ""
    body = f'<p class="mfx-para">{_esc(d["overview"])}</p>' if d["overview"] else ""
    uses = ""
    if d["uses"]:
        uses = f'<div class="mfx-section-title">Common Uses</div>' + _list(d["uses"])
    mech = f'<div class="mfx-section-title">How It Works</div><p class="mfx-para">{_esc(d["mechanism"])}</p>' if d["mechanism"] else ""
    return f'<div class="mfx-card"><h3>Overview</h3>{body}{uses}{mech}</div>'


def dosage_card(d: dict) -> str:
    dos = d["dosage"]
    has_any = any([dos["adult"], dos["pediatric"], dos["max_daily"], dos["personalized"]])
    if not has_any and not dos["notes"]:
        return ""
    rows = ""
    if dos["personalized"]:
        rows += f'<div class="mfx-section-title" style="color:#0369a1">Personalized Dose (for this patient)</div><p class="mfx-para">{_esc(dos["personalized"])}</p>'
    bits = []
    if dos["adult"]:
        bits.append(("Adult", dos["adult"]))
    if dos["pediatric"]:
        bits.append(("Pediatric", dos["pediatric"]))
    if dos["max_daily"]:
        bits.append(("Max / day", dos["max_daily"]))
    bits_html = "".join(
        f'<div><div class="mfx-section-title">{_esc(k)}</div><p class="mfx-para">{_esc(v)}</p></div>'
        for k, v in bits
    )
    notes = _list(dos["notes"]) if dos["notes"] else ""
    return f'<div class="mfx-card"><h3>Dosage</h3>{rows}<div class="mfx-grid">{bits_html}</div>{notes}</div>'


def side_effects_card(d: dict) -> str:
    se = d["side_effects"]
    if not se["common"] and not se["serious"]:
        return ""
    common = f'<div class="mfx-section-title">Common</div>' + _list(se["common"]) if se["common"] else ""
    serious = ""
    if se["serious"]:
        serious = (f'<div class="mfx-alert" style="border-left-color:#f59e0b;background:#fffbeb;border-color:#fde68a;color:#78350f;">'
                   f'<strong>Serious \u2014 seek help if these occur:</strong>'
                   + _list(se["serious"]) + '</div>')
    return f'<div class="mfx-card"><h3>Side Effects</h3>{common}{serious}</div>'


def interactions_card(d: dict) -> str:
    inter = d["interactions"]
    if not inter:
        return ""
    rows = ""
    for i in inter:
        sev = i["severity"] if i["severity"] in ("mild", "moderate", "severe") else "moderate"
        rows += (f'<tr><td><strong>{_esc(i["drug"])}</strong></td>'
                 f'<td><span class="mfx-pill sev-{sev}">{sev.title()}</span></td>'
                 f'<td>{_esc(i["note"])}</td></tr>')
    return (f'<div class="mfx-card"><h3>Interactions</h3>'
            f'<table class="mfx-table"><thead><tr><th>Drug</th><th>Severity</th><th>Notes</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def precautions_card(d: dict) -> str:
    if not d["precautions"] and not d["storage"]:
        return ""
    prec = f'<div class="mfx-section-title">Precautions</div>' + _list(d["precautions"]) if d["precautions"] else ""
    stor = f'<div class="mfx-section-title">Storage</div><p class="mfx-para">{_esc(d["storage"])}</p>' if d["storage"] else ""
    return f'<div class="mfx-card"><h3>Precautions &amp; Storage</h3>{prec}{stor}</div>'


def alternatives_card(d: dict) -> str:
    alts = d["alternatives"]
    if not alts:
        return ""
    rows = ""
    for a in alts:
        rows += (f'<tr><td><strong>{_esc(a["name"])}</strong><br><span class="mfx-muted">{_esc(a["type"])}</span></td>'
                 f'<td>{_esc(a["rationale"])}</td>'
                 f'<td>{_esc(a["savings"])}</td>'
                 f'<td>{_esc(a["considerations"])}</td></tr>')
    return (f'<div class="mfx-card"><h3>Alternatives</h3>'
            f'<table class="mfx-table"><thead><tr><th>Option</th><th>Why</th><th>Savings</th><th>Considerations</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def price_card(d: dict) -> str:
    p = d["price"]
    if not p["range"] and not p["note"]:
        return ""
    sources = ", ".join(p["sources"]) if p["sources"] else "Indicative estimate"
    return (f'<div class="mfx-card"><h3>Indicative Price</h3>'
            f'<p class="mfx-para" style="font-size:20px;font-weight:700;color:#0f766e;">{_esc(p["range"])}</p>'
            f'<p class="mfx-muted">{_esc(p["note"])}</p>'
            f'<div class="mfx-sources">Sources: {_esc(sources)}</div></div>')


def red_flag_alert(d: dict) -> str:
    rf = d["red_flags"]
    if not rf:
        return ""
    items = "".join(f"<li>{_esc(x)}</li>" for x in rf)
    return (f'<div class="mfx-alert"><strong>\u26a0\ufe0f Seek immediate medical attention if:</strong>'
            f'<ul>{items}</ul></div>')


def disclaimer_block(d: dict) -> str:
    disc = d.get("disclaimer") or ""
    return f'<div class="mfx-disc">{_esc(disc)}</div>'


# ---- Full report ----
def render_report(raw) -> str:
    """Normalize + render the complete medicine report as one HTML string."""
    d = normalize_analysis(raw)
    cards = [
        hero_card(d),
        red_flag_alert(d),
        overview_card(d),
        dosage_card(d),
        side_effects_card(d),
        interactions_card(d),
        precautions_card(d),
        alternatives_card(d),
        price_card(d),
    ]
    body = "".join(c for c in cards if c)
    return f'{_BASE_CSS}<div class="mfx-root">{body}{disclaimer_block(d)}</div>'


# ---- Slice renderers (for standalone agent calls / fallback) ----
def render_info(raw) -> str:
    d = normalize_analysis(raw)
    body = "".join(c for c in [hero_card(d), overview_card(d), dosage_card(d),
                               side_effects_card(d), interactions_card(d),
                               precautions_card(d)] if c)
    return f'{_BASE_CSS}<div class="mfx-root">{body}{disclaimer_block(d)}</div>'


def render_alternatives(raw) -> str:
    d = normalize_analysis(raw)
    return _BASE_CSS + '<div class="mfx-root">' + (alternatives_card(d) or '<p class="mfx-muted">No alternatives available.</p>') + disclaimer_block(d) + '</div>'


def render_price(raw) -> str:
    d = normalize_analysis(raw)
    return _BASE_CSS + '<div class="mfx-root">' + (price_card(d) or '<p class="mfx-muted">No price data available.</p>') + disclaimer_block(d) + '</div>'


def render_dosing(raw) -> str:
    d = normalize_analysis(raw)
    return _BASE_CSS + '<div class="mfx-root">' + (dosage_card(d) or '<p class="mfx-muted">No dosing data available.</p>') + disclaimer_block(d) + '</div>'


def fallback_report(name: str, grounding, error: str = "") -> str:
    """A graceful, grounded report when the LLM is unavailable."""
    d = {
        "medicine": {"name": name, "canonical_name": grounding["rxnorm"].get("canonical", ""),
                     "active_ingredient": grounding["openfda"].get("active_ingredient", ""),
                     "drug_class": "", "form": "", "type": "OTC",
                     "pregnancy_category": "", "controlled": False, "confidence": "low"},
        "overview": grounding["wikipedia"] or f"Limited grounded data available for {name}.",
        "uses": [], "mechanism": "",
        "dosage": {"adult": grounding["openfda"].get("dosage", ""), "pediatric": "",
                   "max_daily": "", "personalized": "", "notes": []},
        "side_effects": {"common": [], "serious": grounding["openfda"].get("warnings", [])[:3]},
        "precautions": [], "interactions": [], "alternatives": [],
        "price": {"currency": "INR", "range": "", "note": "Pricing unavailable without AI analysis.", "sources": []},
        "red_flags": [], "storage": "",
        "disclaimer": (error + " | " if error else "") + "Showing grounded data only; AI synthesis was unavailable.",
    }
    return render_report(d)
