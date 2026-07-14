---
title: MediFindX
emoji: 🏥
colorFrom: teal
colorTo: blue
sdk: gradio
app_file: app.py
pinned: false
tags:
  - medical
  - healthcare
  - llm
  - gemini
  - openrouter
  - medicine
license: mit
---

# MediFindX

AI-powered medicine information — type a name, snap a photo, or speak. Get a grounded, personalized report in seconds.

> 🏥 Educational use only. Not a substitute for professional medical advice.

## One page, two modes

- **I know the medicine** — text, photo (AI vision), pharmacy URL, or voice → full analysis
- **I have symptoms** — describe how you feel → AI recommends medicines with rationale

- **Hero search** — text, photo (AI vision), pharmacy URL, or voice.
- **Quick chips** — one-click demo for Paracetamol, Crocin, Azithromycin, etc.
- **Animated 4-step progress** — Identify → Ground → Analyze → Render.
- **Beautiful report** — stat cards, color-coded severity, alternatives comparison table, red-flag alerts.
- **PDF export** — one-click download.
- **Real pharmacy map** — OpenStreetMap, no fake markers.
- **Inline chat** — ask follow-ups about the medicine.

## How it works

1. **Identify** — resolve the medicine name from text, photo (Gemini multimodal vision), URL, or voice (Groq Whisper / browser speech).
2. **Ground** — pull verified facts from RxNorm (NIH), openFDA (official labels), and Wikipedia.
3. **Synthesize** — Gemini 3.5 Flash (15 RPM free tier) merges facts into a structured, personalized report. OpenRouter free models as fallback.
4. **Render** — JSON → polished HTML cards + PDF.

## Multi-provider (zero exhaustion)

| Provider | Role | Free Limit |
|----------|------|-----------|
| **Gemini** `gemini-3.5-flash` | Primary — all analysis, chat, image ID | 15 RPM |
| **OpenRouter** free models | Fallback chain (4 models) | Variable |
| **Circuit breaker** | Prevents exhaustion: 3× 429 → 60s blacklist | Auto |

If both providers are down, the app shows grounded FDA/Wikipedia data.

## Quick start

```bash
pip install -r requirements.txt
cp .env.example .env   # add your keys
python app.py
```

## Environment (`.env`)

| Variable | Required | Description |
|----------|----------|-------------|
| `GEMINI_API_KEY` | Yes | Free from [aistudio.google.com](https://aistudio.google.com/app/apikey) |
| `OPENROUTER_API_KEY` | Yes | Free from [openrouter.ai/keys](https://openrouter.ai/keys) |
| `GROQ_API_KEY` | No | Free from [console.groq.com/keys](https://console.groq.com/keys) for voice |

## Deploy to Hugging Face

1. Create a **Gradio** Space and push this repo.
2. Set `GEMINI_API_KEY` + `OPENROUTER_API_KEY` (and `GROQ_API_KEY`) as Space Secrets.
3. Spaces auto-installs `requirements.txt` and runs `app.py`.

## Tests

```bash
pytest tests/ -q
```

Keyless by default; network calls are mocked.

## Tech

Gradio · Gemini 3.5 Flash · OpenRouter · RxNorm · openFDA · Wikipedia · OpenStreetMap · Folium · fpdf

*Created by Yash Srivastava — [LinkedIn](https://www.linkedin.com/in/yash-srivastava-bbd) · [GitHub](https://github.com/yashsrivastava0)*
