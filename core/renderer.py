"""Renders the medicine analysis into polished HTML cards + PDF.

The output is the hero: stat summary row, color-coded severity, red-flag alerts,
progress animation CSS, and a downloadable PDF.
"""
import html
from core.schemas import normalize_analysis

_STAT_CSS = """
<style>
:root{--teal:#0d9488;--blue:#0369a1;--red:#dc2626;--amber:#f59e0b;--green:#16a34a;--gray:#6b7280;}
.mfx-root{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Arial,sans-serif;color:#1f2937;line-height:1.6;}
.mfx-root *{box-sizing:border-box;}
.mfx-card{background:#fff;border:1px solid #e5e7eb;border-radius:14px;padding:16px 18px;margin:14px 0;box-shadow:0 1px 3px rgba(16,24,40,.06);}
.mfx-card h3{margin:0 0 8px;font-size:14px;letter-spacing:.02em;color:var(--teal);display:flex;align-items:center;gap:8px;text-transform:uppercase;}
.mfx-hero{background:linear-gradient(135deg,#0d9488,#0369a1);color:#fff;border:none;padding:20px 22px;border-radius:16px;margin-bottom:16px;box-shadow:0 8px 24px rgba(13,148,136,.25);}
.mfx-hero h2{margin:0 0 4px;font-size:22px;letter-spacing:-.01em;}
.mfx-hero .sub{opacity:.9;font-size:14px;}
.mfx-hero .meta{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px;align-items:center;}
.mfx-badge{background:rgba(255,255,255,.18);border:1px solid rgba(255,255,255,.3);border-radius:999px;padding:4px 12px;font-size:12px;font-weight:600;}
.mfx-badge.dark{background:rgba(0,0,0,.15);border-color:rgba(0,0,0,.2);}
.mfx-stat-row{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:16px 0;}
@media(max-width:640px){.mfx-stat-row{grid-template-columns:repeat(2,1fr);}}
.mfx-stat{background:#fff;border:1px solid #e5e7eb;border-radius:12px;padding:14px;text-align:center;box-shadow:0 1px 2px rgba(16,24,40,.04);}
.mfx-stat .val{font-size:22px;font-weight:700;color:var(--teal);margin:4px 0;}
.mfx-stat .lbl{font-size:11px;color:var(--gray);text-transform:uppercase;letter-spacing:.04em;}
.mfx-stat.danger .val{color:var(--red);}
.mfx-stat.warn .val{color:var(--amber);}
.mfx-pill{display:inline-block;padding:2px 9px;border-radius:6px;font-size:12px;font-weight:600;margin:2px 4px 2px 0;}
.mfx-pill.otc{background:#dcfce7;color:#166534;}
.mfx-pill.rx{background:#fee2e2;color:#991b1b;}
.mfx-pill.warn{background:#fef3c7;color:#92400e;}
.mfx-pill.mild{background:#dcfce7;color:#166534;}
.mfx-pill.moderate{background:#fef3c7;color:#92400e;}
.mfx-pill.severe{background:#fee2e2;color:#991b1b;}
.mfx-conf{font-size:12px;font-weight:700;padding:3px 10px;border-radius:999px;}
.mfx-conf.high{background:#dcfce7;color:#166534;}
.mfx-conf.medium{background:#fef3c7;color:#92400e;}
.mfx-conf.low{background:#fee2e2;color:#991b1b;}
.mfx-list{margin:4px 0;padding-left:16px;}
.mfx-list li{margin:3px 0;font-size:14px;}
.mfx-para{margin:4px 0;color:#374151;font-size:14px;}
.mfx-alert{background:#fef2f2;border:1px solid #fecaca;border-left:5px solid var(--red);border-radius:10px;padding:12px 14px;margin:14px 0;color:#7f1d1d;}
.mfx-alert strong{color:#991b1b;}
.mfx-alert ul{margin:6px 0 0;padding-left:16px;}
.mfx-table{width:100%;border-collapse:collapse;margin:8px 0;font-size:13px;}
.mfx-table th{background:#f0fdfa;color:var(--teal);text-align:left;padding:8px 10px;border-bottom:2px solid #ccfbf1;font-size:11px;text-transform:uppercase;}
.mfx-table td{padding:8px 10px;border-bottom:1px solid #f1f5f9;vertical-align:top;}
.mfx-table tr:last-child td{border-bottom:none;}
.mfx-sources{font-size:12px;color:var(--gray);margin-top:10px;border-top:1px dashed #e5e7eb;padding-top:8px;}
.mfx-disc{font-size:12px;color:var(--gray);background:#f9fafb;border-radius:8px;padding:10px 12px;margin-top:12px;border:1px solid #f3f4f6;}
.mfx-section-title{font-weight:700;color:var(--teal);margin:2px 0 4px;font-size:12px;}
.mfx-muted{color:var(--gray);font-size:13px;}

/* progress animation */
@keyframes mfx-pulse{0%{opacity:1}50%{opacity:.6}100%{opacity:1}}
.mfx-progress{display:flex;gap:10px;align-items:center;padding:16px 20px;background:#f0fdfa;border:1px solid #99f6e4;border-radius:14px;margin:12px 0;}
.mfx-progress .step{display:flex;align-items:center;gap:6px;font-size:13px;color:var(--teal);}
.mfx-progress .step.active{font-weight:700;animation:mfx-pulse 1.5s infinite;}
.mfx-progress .step.done{color:var(--green);}
.mfx-progress .sep{width:20px;height:1px;background:#99f6e4;}

/* symptom recommendation cards */
.mfx-sx-hero{background:linear-gradient(135deg,#7c3aed,#6366f1);color:#fff;border:none;padding:18px 20px;border-radius:16px;margin-bottom:16px;box-shadow:0 8px 24px rgba(124,58,237,.2);}
.mfx-sx-hero h2{font-size:18px;margin:0 0 4px;}
.mfx-sx-hero .mfx-badge{background:rgba(255,255,255,.2);}
.mfx-rec-card{background:#fff;border:2px solid #e5e7eb;border-radius:14px;padding:16px 18px;margin:10px 0;cursor:pointer;transition:all .15s;box-shadow:0 1px 3px rgba(16,24,40,.05);}
.mfx-rec-card:hover{border-color:var(--teal);box-shadow:0 4px 12px rgba(13,148,136,.15);transform:translateY(-1px);}
.mfx-rec-card .rec-name{font-size:16px;font-weight:700;color:var(--teal);margin-bottom:4px;}
.mfx-rec-card .rec-why{font-size:13px;color:#374151;margin-bottom:8px;}
.mfx-rec-card .rec-meta{display:flex;flex-wrap:wrap;gap:6px;align-items:center;font-size:12px;}
.mfx-rec-card .rec-detail{display:none;margin-top:8px;padding-top:8px;border-top:1px solid #f1f5f9;font-size:13px;}
.mfx-rec-card.expanded .rec-detail{display:block;}
.mfx-sx-section{margin-top:2px;}
</style>
"""


def _esc(s) -> str:
    return html.escape(str(s or ""))


def _list(items) -> str:
    if not items:
        return '<p class="mfx-muted">Not available.</p>'
    return "<ul class=\"mfx-list\">" + "".join(f"<li>{_esc(i)}</li>" for i in items) + "</ul>" if items else '<p class="mfx-muted">None listed.</p>'


def progress_html(stage: int, total: int = 4) -> str:
    stages = ["Identify", "Ground", "Analyze", "Render"]
    out = '<div class="mfx-progress">'
    for i, name in enumerate(stages):
        cls = "active" if i == stage - 1 else ("done" if i < stage - 1 else "")
        out += f'<span class="step {cls}">{i+1}. {name}</span>'
        if i < total - 1:
            out += '<span class="sep"></span>'
    out += '</div>'
    return out


def stat_cards(d: dict) -> str:
    m = d["medicine"]
    dos = d["dosage"]
    pr = d["price"]
    alts = d["alternatives"]
    se = d["side_effects"]

    items = [
        ("Dosage (adult)", dos["adult"][:50] if dos["adult"] else "See details", ""),
        ("Price (indicative, " + (pr.get("currency") or "INR") + ")",
         pr["range"].replace("\u20b9", "")[:40] if pr["range"] else "—", ""),
        ("Alternatives", str(len(alts)) if alts else "0", ""),
        ("Safety Alerts", str(len(se["serious"])) if se["serious"] else "0",
         "danger" if se["serious"] else ""),
    ]
    return '<div class="mfx-stat-row">' + "".join(
        f'<div class="mfx-stat {cls}"><div class="lbl">{lbl}</div><div class="val">{val}</div></div>'
        for lbl, val, cls in items
    ) + '</div>'


def hero_card(d: dict) -> str:
    m = d["medicine"]
    name = m["name"] or m["canonical_name"] or "Unknown"
    sub = " \u2022 ".join(x for x in [m["canonical_name"], m["active_ingredient"], m["drug_class"]] if x)
    badges = f'<span class="mfx-pill {"otc" if m["type"].upper().startswith("OTC") else "rx"}">{_esc(m["type"])}</span>'
    badges += f'<span class="mfx-conf {m["confidence"]}">Confidence: {m["confidence"].title()}</span>'
    if m["drug_class"]:
        badges += f'<span class="mfx-badge">{_esc(m["drug_class"])}</span>'
    if m["pregnancy_category"]:
        badges += f'<span class="mfx-badge dark">{_esc(m["pregnancy_category"])}</span>'
    if m["controlled"]:
        badges += '<span class="mfx-badge dark">Controlled</span>'
    return f'<div class="mfx-hero"><h2>{_esc(name)}</h2><div class="sub">{_esc(sub)}</div><div class="meta">{badges}</div></div>'


def overview_card(d: dict) -> str:
    parts = []
    if d["overview"]:
        parts.append(f'<p class="mfx-para">{_esc(d["overview"])}</p>')
    if d["uses"]:
        parts.append('<div class="mfx-section-title">Common Uses</div>' + _list(d["uses"]))
    if d["mechanism"]:
        parts.append('<div class="mfx-section-title">How It Works</div>' + f'<p class="mfx-para">{_esc(d["mechanism"])}</p>')
    return f'<div class="mfx-card"><h3>Overview</h3>{"".join(parts)}</div>' if parts else ""


def dosage_card(d: dict) -> str:
    dos = d["dosage"]
    if not any([dos["adult"], dos["pediatric"], dos["max_daily"], dos["personalized"], dos["notes"]]):
        return ""
    parts = []
    if dos["personalized"]:
        parts.append(f'<div class="mfx-section-title" style="color:var(--blue)">Personalized (for this patient)</div><p class="mfx-para">{_esc(dos["personalized"])}</p>')
    for k in [("Adult", "adult"), ("Pediatric", "pediatric"), ("Max/Day", "max_daily")]:
        if dos[k[1]]:
            parts.append(f'<div class="mfx-section-title">{k[0]}</div><p class="mfx-para">{_esc(dos[k[1]])}</p>')
    if dos["notes"]:
        parts.append(_list(dos["notes"]))
    return f'<div class="mfx-card"><h3>Dosage</h3>{"".join(parts)}</div>'


def side_effects_card(d: dict) -> str:
    se = d["side_effects"]
    if not se["common"] and not se["serious"]:
        return ""
    parts = []
    if se["common"]:
        parts.append('<div class="mfx-section-title">Common</div>' + _list(se["common"]))
    if se["serious"]:
        parts.append(f'<div class="mfx-alert" style="border-left-color:var(--amber);background:#fffbeb;border-color:#fde68a;color:#78350f;"><strong>Serious — seek help if these occur:</strong>' + _list(se["serious"]) + '</div>')
    return f'<div class="mfx-card"><h3>Side Effects</h3>{"".join(parts)}</div>'


def interactions_card(d: dict) -> str:
    inter = d["interactions"]
    if not inter:
        return ""
    rows = "".join(
        f'<tr><td><strong>{_esc(i["drug"])}</strong></td>'
        f'<td><span class="mfx-pill {i.get("severity","moderate")}">{i.get("severity","moderate").title()}</span></td>'
        f'<td>{_esc(i.get("note",""))}</td></tr>'
        for i in inter
    )
    return f'<div class="mfx-card"><h3>Interactions</h3><table class="mfx-table"><thead><tr><th>Drug</th><th>Severity</th><th>Note</th></tr></thead><tbody>{rows}</tbody></table></div>'


def precautions_card(d: dict) -> str:
    parts = []
    if d["precautions"]:
        parts.append('<div class="mfx-section-title">Precautions</div>' + _list(d["precautions"]))
    if d.get("storage"):
        parts.append(f'<div class="mfx-section-title">Storage</div><p class="mfx-para">{_esc(d["storage"])}</p>')
    return f'<div class="mfx-card"><h3>Precautions &amp; Storage</h3>{"".join(parts)}</div>' if parts else ""


def alternatives_card(d: dict) -> str:
    alts = d["alternatives"]
    if not alts:
        return ""
    rows = "".join(
        f'<tr><td><strong>{_esc(a["name"])}</strong><br><span class="mfx-muted">{_esc(a.get("type",""))}</span></td>'
        f'<td>{_esc(a.get("rationale",""))}</td><td>{_esc(a.get("savings",""))}</td>'
        f'<td>{_esc(a.get("considerations",""))}</td></tr>'
        for a in alts
    )
    return f'<div class="mfx-card"><h3>Alternatives</h3><table class="mfx-table"><thead><tr><th>Option</th><th>Why</th><th>Savings</th><th>Considerations</th></tr></thead><tbody>{rows}</tbody></table></div>'


def price_card(d: dict) -> str:
    p = d["price"]
    if not p.get("range"):
        return ""
    srcs = ", ".join(p.get("sources") or ["Indicative estimate"])
    return f'<div class="mfx-card"><h3>Indicative Price ({p.get("currency","INR")})</h3><p class="mfx-para" style="font-size:20px;font-weight:700;color:var(--teal);">{_esc(p["range"])}</p><p class="mfx-muted">{_esc(p.get("note",""))}</p><div class="mfx-sources">Sources: {_esc(srcs)}</div></div>'


def red_flag_alert(d: dict) -> str:
    rf = d["red_flags"]
    if not rf:
        return ""
    return '<div class="mfx-alert"><strong>\u26a0\ufe0f Seek immediate medical attention if:</strong><ul>' + "".join(f"<li>{_esc(x)}</li>" for x in rf) + '</ul></div>'


def disclaimer_block(d: dict) -> str:
    disc = d.get("disclaimer") or ""
    return f'<div class="mfx-disc">{_esc(disc)}</div>' if disc else ""


def render_report(raw) -> str:
    """Full analysis → beautiful HTML report string."""
    d = normalize_analysis(raw)
    cards = [
        hero_card(d),
        red_flag_alert(d),
        stat_cards(d),
        overview_card(d),
        dosage_card(d),
        side_effects_card(d),
        interactions_card(d),
        precautions_card(d),
        alternatives_card(d),
        price_card(d),
    ]
    body = "".join(c for c in cards if c)
    return f'{_STAT_CSS}<div class="mfx-root">{body}{disclaimer_block(d)}</div>'


def render_error(name: str, grounding, error: str = "") -> str:
    """Graceful grounded-only fallback when LLM is unavailable."""
    fda = grounding.get("openfda", {})
    rx = grounding.get("rxnorm", {})
    d = {
        "medicine": {"name": name, "canonical_name": rx.get("canonical", ""),
                     "active_ingredient": fda.get("active_ingredient", ""),
                     "drug_class": "", "form": "", "type": "OTC",
                     "pregnancy_category": "", "controlled": False, "confidence": "low"},
        "overview": grounding.get("wikipedia", "") or f"Grounded data for {name}.",
        "uses": [fda.get("purpose", "")] if fda.get("purpose") else [],
        "mechanism": "", "dosage": {"adult": fda.get("dosage", ""), "pediatric": "",
                                    "max_daily": "", "personalized": "", "notes": []},
        "side_effects": {"common": [], "serious": fda.get("warnings", [])[:3]},
        "precautions": [], "interactions": [], "alternatives": [],
        "price": {"currency": "INR", "range": "", "note": "Pricing unavailable without AI.", "sources": []},
        "red_flags": [], "storage": "",
        "disclaimer": (error + " | " if error else "") + "Showing grounded data only; AI synthesis was unavailable.",
    }
    return render_report(d)


# --------------- symptom analysis rendering -------------------
def render_symptom_analysis(data: dict) -> str:
    """Render symptom-based medicine recommendations as interactive cards.

    Each card has a 'click to analyze' action that the app.py JS picks up
    via the CSS class .mfx-rec-card.
    """
    if not data or not data.get("recommendations"):
        body = '<div class="mfx-card"><h3>No recommendations</h3><p class="mfx-muted">Could not generate recommendations from your symptoms. Please consult a healthcare professional.</p></div>'
        return f'{_STAT_CSS}<div class="mfx-root">{body}{disclaimer_block(data)}</div>'

    emergency = data.get("red_flags_emergency", False)
    parts = []

    # Hero
    if emergency:
        parts.append(
            '<div class="mfx-alert" style="font-size:15px;"><strong>🚨 EMERGENCY</strong><br>'
            + _esc(data.get("symptom_summary", ""))
            + '<br><strong>Stop and call emergency services immediately.</strong></div>'
        )

    parts.append(f'<div class="mfx-sx-hero"><h2>Symptom Analysis</h2>'
                 f'<p style="font-size:13px;opacity:.9;margin:4px 0;">{_esc(data.get("symptom_summary", ""))}</p>'
                 f'<div class="mfx-badges" style="margin-top:8px;">'
                 f'<span class="mfx-badge">Confidence: {_esc(data.get("confidence_overall","medium"))}</span>'
                 f'</div></div>')

    # Possible conditions
    if data.get("possible_conditions"):
        parts.append(f'<div class="mfx-card"><h3>Possible conditions</h3>' + _list(data["possible_conditions"])
                     + '<p class="mfx-muted">These are possibilities, not a diagnosis. See a doctor to confirm.</p></div>')

    # Recommendations
    if not emergency:
        parts.append('<div class="mfx-card"><h3>Recommended medicines</h3><p class="mfx-muted">Click any medicine to get full details — or type the name in the search bar above.</p>')
        for r in data["recommendations"]:
            name = _esc(r.get("medicine", ""))
            pill = "otc" if "OTC" in r.get("type", "").upper() else "rx"
            conf = r.get("confidence", "medium").lower()
            if conf not in ("high", "medium", "low"):
                conf = "medium"
            parts.append(
                f'<div class="mfx-rec-card" onclick="var t=document.querySelector(\'#med-name-input textarea\');'
                f'if(t){{t.value=\'{name}\';t.dispatchEvent(new Event(\'input\',{{bubbles:true}}));'
                f't.dispatchEvent(new KeyboardEvent(\'keydown\',{{key:\'Enter\',bubbles:true}}));}}'
                f'window.scrollTo({{top:0,behavior:\'smooth\'}});">'
                f'<div class="rec-name">{name} <span class="mfx-pill {pill}">{_esc(r.get("type",""))}</span>'
                f'<span class="mfx-conf {conf}" style="margin-left:6px;">{conf.title()}</span></div>'
                f'<div class="rec-why">{_esc(r.get("rationale",""))}</div>'
                f'<div class="rec-meta">'
                f'<span class="mfx-badge" style="background:#f0fdfa;color:var(--teal);border:1px solid #99f6e4;">Dose: {_esc(r.get("typical_dosage",""))}</span>'
                f'<span class="mfx-badge" style="background:#fef3c7;color:#92400e;border:1px solid #fde68a;">{_esc(r.get("precautions",""))}</span>'
                f'</div></div>'
            )
        parts.append('</div>')

    # Self-care tips
    if data.get("self_care"):
        parts.append('<div class="mfx-card"><h3>Self-care tips</h3>' + _list(data["self_care"]) + '</div>')

    # Red flags
    if data.get("red_flags"):
        parts.append(
            '<div class="mfx-alert"><strong>⚠️ See a doctor immediately if:</strong><ul>'
            + "".join(f"<li>{_esc(x)}</li>" for x in data["red_flags"])
            + '</ul></div>'
        )

    body = "".join(parts)
    return f'{_STAT_CSS}<div class="mfx-root">{body}{disclaimer_block(data)}</div>'
