"""MediFindX — AI-powered medicine information & symptom assistant.

Single-page dual-mode UI:
  Mode 1: "I know the medicine" — text / photo / URL / voice → rich analysis
  Mode 2: "I have symptoms"     — describe what's wrong → AI recommends medicines

Multi-provider: Gemini 3.5 Flash (primary, 15 RPM) + OpenRouter fallback.
Zero tabs. Everything flows on one page.
"""
import gradio as gr

from core.identify import from_text, from_image, from_url
from core.analyze import analyze
from core.symptoms import analyze_symptoms
from core.renderer import render_report, render_symptom_analysis, render_error, progress_html
from core.chat import ask_stream
from core.pharmacy import find_nearest_pharmacies
from core.pdf import generate_pdf
from core.grounding import gather_grounding
from agents.agent_e_voice_input import transcribe_audio, groq_available
import config

# ── CSS ──────────────────────────────────────────────────────────────────
CSS = """
:root{--teal:#0d9488;--purple:#7c3aed;}
#hero{max-width:740px;margin:0 auto;text-align:center;}
#hero h1{font-size:28px;color:var(--teal);margin:0 0 4px;}
#hero .sub{color:#6b7280;font-size:14px;margin-bottom:14px;}
#hero .badge-row{display:flex;justify-content:center;gap:6px;flex-wrap:wrap;}
.pill-mode{display:inline-flex;align-items:center;gap:6px;padding:8px 16px;border-radius:999px;font-size:13px;font-weight:600;cursor:pointer;border:2px solid #e5e7eb;background:#fff;color:#374151;transition:all .15s;text-decoration:none;}
.pill-mode.active{border-color:var(--teal);background:#f0fdfa;color:var(--teal);}
.pill-mode.sx.active{border-color:var(--purple);background:#f5f3ff;color:var(--purple);}
.privacy{text-align:center;color:#9ca3af;font-size:11px;margin:10px 0 0;}
.gr-button-primary{background:var(--teal)!important;border-color:var(--teal)!important;}
.gr-button-primary.sx{background:var(--purple)!important;border-color:var(--purple)!important;}
footer{visibility:hidden;}
#med-name-input textarea,#sx-box textarea{font-size:16px!important;}
.mfx-out{max-width:860px;margin:0 auto;}
.gradio-container{max-width:960px!important;margin:0 auto;}

/* Quick chips */
.chip{display:inline-block;cursor:pointer;padding:5px 13px;border-radius:999px;font-size:12px;font-weight:600;border:1px solid #cffafe;background:#f0fdfa;color:var(--teal);transition:all .12s;margin:3px 4px;}
.chip:hover{background:var(--teal);color:#fff;border-color:var(--teal);}
"""

# ── Browser mic JS ───────────────────────────────────────────────────────
MIC_HEAD = """<script>
(function(){
  var btn,hint,listening=false,recog=null;
  function bind(){
    btn=document.getElementById('mfx-mic'),hint=document.getElementById('mfx-mic-hint');
    if(!btn||btn.__mfxBound||(!(window.SpeechRecognition||window.webkitSpeechRecognition))){if(btn){btn.disabled=true;btn.style.opacity=.5;}if(hint)hint.textContent='Voice unavailable';return}
    btn.__mfxBound=true;btn.onclick=function(){
      if(listening){recog&&recog.stop();return}
      recog=new (window.SpeechRecognition||window.webkitSpeechRecognition)();recog.lang='en-IN';recog.interimResults=false;recog.maxAlternatives=1;
      listening=true;btn.textContent='Listening...';if(hint)hint.textContent='Listening...';
      recog.onresult=function(ev){
        var t=document.querySelector('#med-name-input textarea');if(!t)t=document.querySelector('#sx-box textarea');
        if(t){var setter=Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype,'value').set;setter.call(t,ev.results[0][0].transcript);t.dispatchEvent(new Event('input',{bubbles:true}));if(hint)hint.textContent='Heard: '+ev.results[0][0].transcript}
      };
      recog.onerror=function(){if(hint)hint.textContent='Mic error. Type instead.'};
      recog.onend=function(){listening=false;btn.textContent='🎤'};
      recog.start();
    }
  }
  function poll(){bind()||setTimeout(poll,500)}
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',poll);else poll();
  setInterval(bind,4000);
})();</script>"""

# ── Helpers ──────────────────────────────────────────────────────────────
def _ctx(age, weight, gender, pregnant, conditions, meds):
    return {"age": float(age) if age else None,
            "weight": float(weight) if weight else None,
            "gender": gender if gender and gender != "Prefer not to say" else "",
            "pregnant": bool(pregnant),
            "conditions": (conditions or "").strip(),
            "current_meds": (meds or "").strip()}


def _status(msg, ok=False, err=False):
    if err: c = "#fee2e2/#991b1b"
    elif ok: c = "#dcfce7/#166534"
    else: c = "#e0f2fe/#0369a1"
    bg, fg = c.split("/")
    return f'<div style="background:{bg};color:{fg};border-radius:10px;padding:10px 14px;margin:8px 0;font-size:13px;">{msg}</div>'


# ── Mode 1: Medicine Analysis ────────────────────────────────────────────
def run_analysis(mode, text, image, url, audio, age, weight, gender, pregnant, conditions, meds):
    empty = None
    yield progress_html(1), "", empty, "", {}

    name = ""
    if mode == "Text" or mode == "Voice":
        if text:
            name = from_text(text)
    elif mode == "Image":
        if not image:
            yield _status("Upload a medicine photo first.", err=True), "", empty, "", {}
            return
        name = from_image(image)
    elif mode == "URL":
        name = from_url(url)
    elif mode == "Voice" and audio:
        name = from_text(transcribe_audio(audio))

    if not name:
        yield _status("Could not identify a medicine. Try typing the name directly.", err=True), "", empty, "", {}
        return

    yield progress_html(2), "", empty, name, {}
    yield progress_html(3), "", empty, name, {}
    ctx = _ctx(age, weight, gender, pregnant, conditions, meds)
    try:
        analysis, grounding, err = analyze(name, ctx)
    except Exception as e:
        grounding = gather_grounding(name)
        yield progress_html(4), render_error(name, grounding, str(e)), "", name, {}
        return
    report = render_report(analysis)
    try:
        pdf = generate_pdf(analysis)
    except Exception:
        pdf = None
    yield progress_html(4), report, pdf, name, analysis


# ── Mode 2: Symptom Check ────────────────────────────────────────────────
def run_symptoms(desc, duration, severity, age, conditions):
    empty = None
    yield _status("Analyzing your symptoms..."), "", empty, "", {}
    if not desc or not desc.strip():
        yield _status("Please describe your symptoms.", err=True), "", empty, "", {}
        return
    s = analyze_symptoms(desc, duration, severity, age, conditions)
    html = render_symptom_analysis(s)
    yield _status(f"Analysis complete. {len(s['recommendations'])} recommendations found.", ok=True), html, empty, "", {}


# ── Chat ─────────────────────────────────────────────────────────────────
def chat_respond(user_msg, history, current_med):
    history = history or []
    prior = [dict(h) for h in history]
    history = prior + [{"role": "user", "content": user_msg}, {"role": "assistant", "content": ""}]
    yield history
    acc = ""
    for chunk in ask_stream(user_msg, prior, current_med or ""):
        acc += chunk
        history[-1]["content"] = acc
        yield history


def chat_clear():
    return [], ""


# ── Mode switching ───────────────────────────────────────────────────────
def switch_page(pg):
    return (gr.update(visible=(pg == "medicine")),
            gr.update(visible=(pg == "symptoms")))


# ═══════════════════════════ UI ══════════════════════════════════════════
with gr.Blocks(title="MediFindX") as demo:
    analysis_state = gr.State({})
    current_med = gr.State("")

    # ── Hero ──
    gr.HTML("""
    <div id="hero">
      <h1>MediFindX</h1>
      <div class="sub">AI medicine information &amp; symptom assistant — type a name, snap a photo, or describe how you feel</div>
      <div class="privacy">Educational use only. Not medical advice. No data stored.</div>
    </div>
    """)

    # ── Mode toggle (Gradio radio, styled as pills) ──
    page = gr.Radio(["medicine", "symptoms"], value="medicine", label="What would you like to do?",
                     interactive=True, elem_id="page-toggle")

    # ── Page 1: Medicine Search ──
    with gr.Group(visible=True) as page_med:
        with gr.Row(equal_height=True):
            med_mode = gr.Radio(["Text", "Image", "Voice", "URL"], value="Text", label="Input", interactive=True, scale=2)
            with gr.Column(scale=8):
                med_text = gr.Textbox(label="Medicine name", placeholder="e.g. Paracetamol, Crocin, Azithromycin...",
                                       elem_id="med-name-input")
                med_image = gr.Image(label="Medicine pack photo", type="filepath", visible=False, height=180)
                with gr.Group(visible=False) as med_voice:
                    med_audio = gr.Audio(label="Record / upload audio", type="filepath")
                    gr.HTML('<div style="display:flex;align-items:center;gap:6px;margin:2px 0;"><button type="button" id="mfx-mic" style="background:#0d9488;color:#fff;border:none;border-radius:8px;padding:5px 11px;font-size:13px;cursor:pointer;">🎤 Speak</button><span id="mfx-mic-hint" style="color:#6b7280;font-size:11px;">Tap and say a medicine name</span></div>')
                med_url = gr.Textbox(label="Pharmacy product URL", placeholder="https://www.1mg.com/...", visible=False)

        # Quick chips
        gr.HTML("""
        <div style="display:flex;flex-wrap:wrap;gap:4px;margin:6px 0 2px;">
          <span class="chip" onclick="var t=document.querySelector('#med-name-input textarea');t.value='Paracetamol';t.dispatchEvent(new Event('input',{bubbles:true}))">Paracetamol</span>
          <span class="chip" onclick="var t=document.querySelector('#med-name-input textarea');t.value='Crocin';t.dispatchEvent(new Event('input',{bubbles:true}))">Crocin</span>
          <span class="chip" onclick="var t=document.querySelector('#med-name-input textarea');t.value='Azithromycin';t.dispatchEvent(new Event('input',{bubbles:true}))">Azithromycin</span>
          <span class="chip" onclick="var t=document.querySelector('#med-name-input textarea');t.value='Metformin';t.dispatchEvent(new Event('input',{bubbles:true}))">Metformin</span>
          <span class="chip" onclick="var t=document.querySelector('#med-name-input textarea');t.value='Ibuprofen';t.dispatchEvent(new Event('input',{bubbles:true}))">Ibuprofen</span>
          <span class="chip" onclick="var t=document.querySelector('#med-name-input textarea');t.value='Amoxicillin';t.dispatchEvent(new Event('input',{bubbles:true}))">Amoxicillin</span>
          <span class="chip" onclick="var t=document.querySelector('#med-name-input textarea');t.value='Cetirizine';t.dispatchEvent(new Event('input',{bubbles:true}))">Cetirizine</span>
        </div>
        """)

        with gr.Accordion("Personalize (optional)", open=False):
            with gr.Row():
                med_age = gr.Number(label="Age", value=None)
                med_weight = gr.Number(label="Weight (kg)", value=None)
            med_gender = gr.Dropdown(["Prefer not to say", "Male", "Female", "Other"], value="Prefer not to say", label="Gender")
            med_pregnant = gr.Checkbox(label="Pregnant / breastfeeding", value=False)
            med_cond = gr.Textbox(label="Existing conditions", placeholder="e.g. diabetes, hypertension")
            med_meds = gr.Textbox(label="Current medications", placeholder="e.g. metformin, warfarin")

        analyze_btn = gr.Button("Analyze Medicine", variant="primary", size="lg")

        # Mode switching in medicine tab
        def med_toggle(m):
            return (gr.update(visible=(m == "Text")),
                    gr.update(visible=(m == "Image")),
                    gr.update(visible=(m == "Voice")),
                    gr.update(visible=(m == "URL")))
        med_mode.change(med_toggle, med_mode, [med_text, med_image, med_voice, med_url])

    # ── Page 2: Symptom Check ──
    with gr.Group(visible=False) as page_sx:
        gr.Markdown("### Describe how you're feeling")
        sx_desc = gr.Textbox(label="What symptoms are you experiencing?",
                              placeholder="e.g. I've had a headache and fever since yesterday, with body aches and a runny nose...",
                              lines=4, elem_id="sx-box")
        with gr.Row():
            sx_dur = gr.Textbox(label="Duration", placeholder="e.g. 2 days, since yesterday...", scale=2)
            sx_sev = gr.Dropdown(["", "Mild", "Moderate", "Severe"], value="", label="Severity", scale=1)
        with gr.Row():
            sx_age = gr.Number(label="Your age", value=None, scale=1)
            sx_cond = gr.Textbox(label="Existing conditions", placeholder="e.g. asthma, diabetes...", scale=2)

        sx_btn = gr.Button("Check Symptoms", variant="primary", size="lg", elem_classes=["sx"])

    # ── Results (shared) ──
    status_out = gr.HTML("")
    report_out = gr.HTML(elem_classes=["mfx-out"])
    with gr.Row():
        pdf_out = gr.File(label="Download PDF", interactive=False, file_count="single", type="filepath")

    # ── Pharmacy ──
    gr.Markdown("---")
    with gr.Row():
        gr.Markdown("### Find nearby pharmacies")
    with gr.Row():
        city_in = gr.Textbox(label="City", placeholder="New Delhi", scale=3)
        area_in = gr.Textbox(label="Area", placeholder="Connaught Place", scale=3)
        pharm_btn = gr.Button("Find", size="sm", scale=1)
    map_out = gr.HTML()

    # ── Chat ──
    gr.Markdown("---")
    gr.Markdown("### Ask about this medicine or your symptoms")
    chatbot = gr.Chatbot(height=300, placeholder="e.g. Can I take this with ibuprofen? What are the side effects?")
    with gr.Row():
        chat_in = gr.Textbox(label="Your question", placeholder="Ask anything about the medicine...", scale=8)
        send_btn = gr.Button("Send", variant="primary", scale=1)
        clear_btn = gr.Button("Clear", scale=1)
    gr.Markdown("<sub>Conversational assistant for educational use. Always confirm with a healthcare professional.</sub>")

    # ═══════════════════════ Wiring ══════════════════════════════════════
    # Page toggle
    page.change(switch_page, page, [page_med, page_sx])

    # Medicine analysis
    analyze_btn.click(
        run_analysis,
        [med_mode, med_text, med_image, med_url, med_audio, med_age, med_weight, med_gender, med_pregnant, med_cond, med_meds],
        [status_out, report_out, pdf_out, current_med, analysis_state])
    med_text.submit(
        run_analysis,
        [med_mode, med_text, med_image, med_url, med_audio, med_age, med_weight, med_gender, med_pregnant, med_cond, med_meds],
        [status_out, report_out, pdf_out, current_med, analysis_state])

    # Symptom check
    sx_btn.click(
        run_symptoms,
        [sx_desc, sx_dur, sx_sev, sx_age, sx_cond],
        [status_out, report_out, pdf_out, current_med, analysis_state])
    sx_desc.submit(
        run_symptoms,
        [sx_desc, sx_dur, sx_sev, sx_age, sx_cond],
        [status_out, report_out, pdf_out, current_med, analysis_state])

    # Pharmacy
    pharm_btn.click(find_nearest_pharmacies, [city_in, area_in], map_out)

    # Chat
    send_btn.click(chat_respond, [chat_in, chatbot, current_med], [chatbot])
    chat_in.submit(chat_respond, [chat_in, chatbot, current_med], [chatbot])
    clear_btn.click(chat_clear, [], [chatbot, chat_in])


if __name__ == "__main__":
    demo.launch(css=CSS, head=MIC_HEAD)
