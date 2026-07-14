# How MediFindX Works

## Overview
MediFindX is an AI-powered medicine information platform. It grounds every
answer in authoritative keyless sources (RxNorm, openFDA, Wikipedia) and uses a
free LLM (OpenRouter) to synthesize one rich, personalized report.

## Flow
1. **Identify (Agent A):** Resolve a canonical medicine name from text, an image
   (AI vision), a pharmacy URL (scraping), or voice (Groq/browser).
2. **Ground:** Pull verified facts from RxNorm (drug identifier), openFDA
   (official labels: uses, dosage, warnings), and Wikipedia (overview).
3. **Synthesize (Agent I):** One comprehensive structured LLM call merges the
   grounded facts + patient context into a normalized JSON report.
4. **Render:** JSON → polished, color-coded HTML cards (hero, dosing, side
   effects, interactions, alternatives, price, red flags) + PDF export.
5. **Act:** Find real nearby pharmacies (OpenStreetMap) or chat with the
   assistant (Agent H, streaming, red-flag triage).

## Architecture
```
[Input: text/image/URL/voice]
   -> Agent A (identify)
   -> Grounding (RxNorm + openFDA + Wikipedia)
   -> Agent I (one structured LLM call, patient-aware)
   -> Renderer (JSON -> HTML cards + PDF)
   -> [Analyze screen]
   -> Agent F (real pharmacies map) / Agent H (chat)
```

## Graceful degradation
- No `OPENROUTER_API_KEY` → grounded-only report (FDA/Wikipedia), clearly labelled.
- LLM rate-limited → same grounded fallback.
- No `GROQ_API_KEY` → in-browser Web Speech API for voice.
- Overpass down → Nominatim POI fallback for pharmacies.

## Privacy
No personal data is stored. Educational use only; not for emergencies.
