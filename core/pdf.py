"""PDF export for the medicine analysis.

Generates a clean, readable PDF from the normalized analysis dict. Uses the
built-in Helvetica core font (latin-only), so Unicode symbols are transliterated
to ASCII (Rs. for the rupee, - for dashes). This keeps it dependency-free and
reliable on Hugging Face Spaces.
"""
import os

from fpdf import FPDF
from core.schemas import normalize_analysis


def _clean(s) -> str:
    if s is None:
        return ""
    s = str(s)
    s = s.replace("\u20b9", "Rs.").replace("\u2013", "-").replace("\u2014", "-")
    s = s.replace("\u2019", "'").replace("\u201c", '"').replace("\u201d", '"')
    s = s.replace("\u2022", "-").replace("\u00b0", " deg").replace("\u00d7", "x")
    s = s.encode("latin-1", "ignore").decode("latin-1")
    return s


def generate_pdf(raw, filename: str = "") -> str:
    """Write the analysis to a PDF file and return the absolute file path."""
    d = normalize_analysis(raw)
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(15, 118, 110)
    pdf.multi_cell(0, 9, _clean(d["medicine"]["name"] or "Medicine Report"))
    pdf.ln(2)
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(90, 90, 90)
    sub = " | ".join(x for x in [d["medicine"]["canonical_name"],
                                 d["medicine"]["active_ingredient"],
                                 d["medicine"]["drug_class"]] if x)
    if sub:
        pdf.multi_cell(0, 6, _clean(sub))
    pdf.ln(3)

    def heading(t):
        pdf.ln(2)
        pdf.set_font("Helvetica", "B", 12)
        pdf.set_text_color(15, 118, 110)
        pdf.cell(0, 7, _clean(t))
        pdf.ln(7)
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(40, 40, 40)

    def line(t):
        if t:
            pdf.multi_cell(0, 5.5, _clean(t))

    def bullets(items):
        for i in items:
            pdf.multi_cell(0, 5.5, "- " + _clean(i))

    if d["overview"]:
        heading("Overview")
        line(d["overview"])
    if d["uses"]:
        heading("Common Uses")
        bullets(d["uses"])
    if d["mechanism"]:
        heading("How It Works")
        line(d["mechanism"])

    dos = d["dosage"]
    if any([dos["adult"], dos["pediatric"], dos["max_daily"], dos["personalized"]]):
        heading("Dosage")
        if dos["personalized"]:
            line("Personalized: " + dos["personalized"])
        line("Adult: " + dos["adult"]) if dos["adult"] else None
        line("Pediatric: " + dos["pediatric"]) if dos["pediatric"] else None
        line("Max/day: " + dos["max_daily"]) if dos["max_daily"] else None
        if dos["notes"]:
            bullets(dos["notes"])

    se = d["side_effects"]
    if se["common"]:
        heading("Common Side Effects")
        bullets(se["common"])
    if se["serious"]:
        heading("Serious Side Effects - Seek Help")
        bullets(se["serious"])

    if d["interactions"]:
        heading("Interactions")
        for i in d["interactions"]:
            line(f"{i['drug']} ({i['severity'].title()}): {i['note']}")

    if d["precautions"]:
        heading("Precautions")
        bullets(d["precautions"])
    if d["storage"]:
        heading("Storage")
        line(d["storage"])

    if d["alternatives"]:
        heading("Alternatives")
        for a in d["alternatives"]:
            line(f"{a['name']} ({a['type']}): {a['rationale']} Savings: {a['savings']}. "
                 f"Considerations: {a['considerations']}")

    p = d["price"]
    if p["range"] or p["note"]:
        heading("Indicative Price (India)")
        line(p["range"])
        line(p["note"])

    if d["red_flags"]:
        heading("Red Flags - Seek Immediate Care")
        bullets(d["red_flags"])

    heading("Disclaimer")
    line(d["disclaimer"] or "For educational use only. Consult a healthcare professional.")

    if not filename:
        name = _clean((d["medicine"]["name"] or "MediFindX_report").replace(" ", "_"))[:40]
        filename = f"{name}.pdf"
    pdf.output(filename)
    return os.path.abspath(filename)
