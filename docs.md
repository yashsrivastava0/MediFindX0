# MediFindX — Documentation

## Table of Contents
- [Overview](#overview)
- [User Flows](#user-flows)
- [System Architecture](#system-architecture)
- [Module Reference](#module-reference)
- [Data Flow](#data-flow)
- [Multi-Provider Strategy](#multi-provider-strategy)
- [Grounding Process](#grounding-process)
- [UI Layout](#ui-layout)
- [Configuration](#configuration)
- [Deployment](#deployment)
- [How to Extend](#how-to-extend)

---

## Overview

**MediFindX** is an AI-powered medicine information platform. It answers two questions:

1. **"What is this medicine?"** — You type a name (e.g. "Paracetamol"), snap a photo of a medicine strip, paste a pharmacy URL, or speak. MediFindX gives you a grounded, personalized report: what the medicine is, how it works, safe dosing, side effects, drug interactions, cheaper alternatives, indicative India pricing (INR), and real nearby pharmacies on a map.

2. **"I have these symptoms — what should I take?"** — You describe how you're feeling (e.g. "headache and fever for 2 days, body aches, runny nose"). The AI suggests possible medicines with rationale, dosage, and precautions. Each suggestion is one click away from a full analysis.

Everything is free-tier, runs on Hugging Face Spaces CPU, and uses only keyless authoritative sources (RxNorm, openFDA, Wikipedia) to ground every fact. No random numbers, no fake data.

---

## User Flows

### Flow 1 — "I know the medicine name"

```
User types "Crocin" or snaps a photo
       │
       ▼
┌──────────────────┐
│ 1. IDENTIFY      │  → AI normalizes text / reads photo (Gemini multimodal)
└──────┬───────────┘
       ▼
┌──────────────────┐
│ 2. GROUND        │  → RxNorm (drug ID) + openFDA (label) + Wikipedia
└──────┬───────────┘       (all keyless, free)
       ▼
┌──────────────────┐
│ 3. SYNTHESIZE    │  → Gemini 3.5 Flash merges facts into structured JSON
└──────┬───────────┘       (personalized if patient age/weight given)
       ▼
┌──────────────────┐
│ 4. RENDER        │  → JSON → HTML cards (hero, stat row, dosage, side effects,
└──────┬───────────┘       interactions table, alternatives, price, red flags)
       ▼
   📥 PDF download
   💬 Ask follow-up questions (chat)
   📍 Find nearby pharmacies
```

### Flow 2 — "I have symptoms"

```
User describes: "headache and fever for 2 days, body aches, runny nose"
       │
       ▼
┌──────────────────┐
│ ANALYZE SYMPTOMS │  → Gemini 3.5 Flash with medical triage prompt
└──────┬───────────┘
       ▼
┌──────────────────┐
│ RECOMMENDATIONS  │  → List of 2-4 medicines with:
└──────┬───────────┘       rationale, dosage, precautions, confidence
       ▼
   Click any recommendation → auto-runs Flow 1 (full analysis)
```

---

## System Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                        app.py (UI)                           │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐       │
│  │ Medicine mode│  │ Symptom mode │  │ Chat + Map  │       │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘       │
└─────────┼──────────────────┼──────────────────┼─────────────┘
          │                  │                  │
          ▼                  ▼                  ▼
┌─────────────────────────────────────────────────────────────┐
│                     core/ (backend)                           │
│                                                              │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌─────────────┐ │
│  │identify  │  │analyze   │  │symptoms  │  │chat         │ │
│  │.py       │  │.py       │  │.py       │  │.py          │ │
│  │(Agent A) │  │(B/C/D/G/I)│  │(NEW)     │  │(Agent H)    │ │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └──────┬──────┘ │
│       │             │             │                │        │
│       ▼             ▼             ▼                ▼        │
│  ┌──────────────────────────────────────────────────────┐   │
│  │                    llm.py                             │   │
│  │  Multi-provider: Gemini primary → OpenRouter fallback│   │
│  │  Circuit breaker, TTL cache, retries                 │   │
│  └──────────────────────────────────────────────────────┘   │
│       │                                                      │
│       ▼                                                      │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌─────────────┐ │
│  │grounding │  │schemas   │  │renderer  │  │pharmacy     │ │
│  │.py       │  │.py       │  │.py       │  │.py          │ │
│  │RxNorm+   │  │JSON      │  │JSON→HTML │  │(Agent F)    │ │
│  │FDA+Wiki  │  │normalize │  │+PDF      │  │             │ │
│  └──────────┘  └──────────┘  └──────────┘  └─────────────┘ │
└─────────────────────────────────────────────────────────────┘
          │                  │
          ▼                  ▼
┌──────────────────┐  ┌──────────────────┐
│ External APIs    │  │ User Output      │
│ Gemini (1°)      │  │ HTML Cards       │
│ OpenRouter (2°)  │  │ PDF Download     │
│ RxNorm           │  │ Pharmacy Map     │
│ openFDA          │  │ Chat Messages    │
│ Wikipedia        │  │                  │
│ Nominatim/OSM    │  │                  │
└──────────────────┘  └──────────────────┘
```

---

## Module Reference

### `config.py` — Central Configuration

Reads from `.env` (environment variables). On Hugging Face Spaces, these become **Space Secrets**.

| Variable | Required | Purpose |
|----------|----------|---------|
| `GEMINI_API_KEY` | Yes | Google Gemini API key (primary LLM) |
| `OPENROUTER_API_KEY` | Yes | OpenRouter API key (fallback LLM) |
| `GROQ_API_KEY` | No | Groq Whisper key (voice transcription) |
| `MEDIFINDX_GEMINI_MODEL` | No | Gemini model (default: `gemini-3.5-flash`) |
| `MEDIFINDX_LLM_MODEL` | No | OpenRouter primary model |
| `MEDIFINDX_LLM_FALLBACKS` | No | Comma-separated OpenRouter fallback chain |
| `MEDIFINDX_REGION` | No | Default: `IN` |
| `MEDIFINDX_CURRENCY` | No | Default: `INR` |

Helper functions: `has_gemini()`, `has_openrouter()`, `has_groq()`, `has_any_llm()`. The app degrades gracefully when keys are missing (shows grounded FDA/Wikipedia data).

### `core/llm.py` — Multi-Provider LLM Client

The heart of the system. Provides a unified interface over two free providers:

- **Gemini** (`gemini-3.5-flash` via Google AI Studio) — Primary. 15 RPM free tier, 1M context, multimodal (text + vision in one model). Uses OpenAI-compatible endpoint at `generativelanguage.googleapis.com/v1beta/openai/chat/completions` with `Authorization: Bearer {key}`.

- **OpenRouter** — Fallback chain. Tries `MEDIFINDX_LLM_MODEL` first, then `MEDIFINDX_LLM_FALLBACKS` (comma-separated). Currently: Gemma 4 26B → Nemotron 3 Nano 30B → Nemotron 3 Super 120B → Nemotron 3 Ultra 550B.

**Circuit breaker**: If a provider returns 3 consecutive 429 (rate-limited) responses, it's blacklisted for 60 seconds. Successful responses reset the counter. This prevents constantly retrying a dead provider and exhausting the other.

**TTL cache** (`cachetools.TTLCache`, 6-hour TTL): Identical requests (same messages, temperature, json_mode) return cached results, reducing API calls.

**Key functions:**
| Function | Purpose |
|----------|---------|
| `chat()` | Single completion. Tries Gemini → OpenRouter. Raises `RuntimeError` if all fail. |
| `chat_json()` | Returns parsed `dict`. Auto-retries without `json_mode` if parse fails. |
| `chat_stream()` | Streaming generator for chat UI. Yields word-by-word chunks. |
| `vision_describe()` | Sends an image to Gemini's multimodal endpoint. Reads medicine text from pill strip photos. |

**JSON parsing**: `_extract_json()` is a robust parser that:
1. Strips markdown code fences (```json ... ```)
2. Tries direct `json.loads()`
3. Finds the first `{` to last `}` or `[` to last `]` and retries

### `core/identify.py` — Medicine Name Resolution

Resolves a canonical medicine name from any input:

| Function | Input | Method |
|----------|-------|--------|
| `from_text()` | Free text | LLM normalizes: "Crocin 650mg Tablet" → "Crocin" |
| `from_image()` | Photo filepath | Gemini multimodal vision reads the pill strip label |
| `from_url()` | Pharmacy URL | BS4 scrapes the page → LLM extracts the name |
| `identify()` | Any of above | Tries each input in order, returns first match |

Fallback (no LLM): regex strips dosage units (`mg`, `mcg`, `tablet`, etc.) and trailing bare numbers.

### `core/analyze.py` — Medicine Analysis Pipeline

Merges what were separate agents B (Info), C (Price), D (Alternatives), G (Dosing), and I (Aggregator) into **one structured LLM call**.

```
analyze(name, patient_ctx)
       │
       ├── 1. gather_grounding(name) → RxNorm + openFDA + Wikipedia
       │
       ├── 2. Build prompt: system (pharmacist AI) + grounding (verified facts)
       │                     + patient context (age, weight, conditions, pregnancy)
       │                     + strict JSON schema
       │
       ├── 3. chat_json() → single LLM call (Gemini primary, OpenRouter fallback)
       │
       └── 4. normalize_analysis() → guarantee all keys present
```

Returns: `(analysis_dict, grounding_dict, error_string)`.

**Grounded-only fallback**: If no LLM is available, `_grounded()` builds a report purely from FDA/Wikipedia data. This means the app *always* shows something useful.

**In-memory cache**: The last analysis is cached by `(name + patient_ctx)` key. Running again for the same medicine uses the cached result.

### `core/symptoms.py` — Symptom-to-Medicine Recommendations

User describes symptoms → AI suggests possible medicines.

```
analyze_symptoms(description, duration, severity, age, conditions)
       │
       ├── Build prompt with strict medical triage system message
       │   - Emergency detection (chest pain, breathing difficulty → flag)
       │   - Suggest 2-4 OTC/prescription medicines with rationale
       │   - Include dosage, precautions, self-care tips
       │   - Always emphasize: "see a doctor for diagnosis"
       │
       └── chat_json() → normalize → return dict
```

The returned dict contains:
- `red_flags_emergency` — whether this sounds like an emergency
- `symptom_summary` — what the AI understood
- `possible_conditions` — 2-4 possible conditions (not a diagnosis)
- `recommendations` — list of medicines with `medicine`, `type`, `rationale`, `typical_dosage`, `precautions`, `confidence`
- `self_care` — simple self-care suggestions
- `red_flags` — symptoms that mean "see a doctor NOW"

### `core/grounding.py` — Authoritative Fact Sources

Fetches verified medical facts from 3 keyless (no API key needed) public APIs:

| Source | API | What It Provides |
|--------|-----|-----------------|
| **RxNorm** | `rxnav.nlm.nih.gov` | Stable drug identifier (RxCUI). Paracetamol → RxCUI 161. |
| **openFDA** | `api.fda.gov` | Official FDA drug labels: active ingredient, brand names, purpose, indications, dosage, warnings |
| **Wikipedia** | `en.wikipedia.org` | Plain-language overview (REST API summary endpoint) |

`gather_grounding(name)` → aggregates all three into one dict.

`grounding_as_text(grounding_dict)` → formats as a compact text block injected into the LLM prompt as "VERIFIED FACTS — do not contradict".

IN→US name aliases: `paracetamol → acetaminophen`, `crocin → acetaminophen`, `dolo → acetaminophen`, `brufen → ibuprofen`, `disprin → aspirin`, etc.

### `core/schemas.py` — JSON Schema & Normalization

Defines the canonical JSON structure for a medicine analysis. The `EMPTY` dict is the baseline (every key present, empty values).

`normalize_analysis(raw_dict)` — coercion layer:
- Str→List for single strings in array fields
- Type coercion (str/number → string)
- Missing key backfill from `EMPTY`
- Confidence field validation (must be "high"/"medium"/"low")
- Nested object normalization (interactions, alternatives, price)

This means the renderer *never* crashes on malformed LLM output.

### `core/renderer.py` — JSON → Beautiful HTML

Transforms the normalized analysis dict into polished, responsive HTML cards. Every section becomes a styled, color-coded card.

Output sections:
1. **Hero card** — gradient header with medicine name, drug class, OTC/Rx badge, confidence, pregnancy category
2. **Red-flag alert** — red banner with urgent symptoms (only if present)
3. **Stat row** — 4 mini-cards: Dosage, Indicative Price, Alternatives count, Safety Alerts count
4. **Overview** — plain-language summary + common uses + mechanism
5. **Dosage** — personalized (blue), adult, pediatric, max/day, notes
6. **Side Effects** — common (neutral) + serious (amber alert)
7. **Interactions** — severity-coded table (mild=green, moderate=amber, severe=red)
8. **Precautions & Storage**
9. **Alternatives** — comparison table: option, rationale, savings, considerations
10. **Indicative Price** — large ₹ value with disclaimer
11. **Disclaimer footer**

**Symptom rendering** (`render_symptom_analysis`):
- Emergency banner (if detected)
- Symptom summary hero (purple gradient)
- Possible conditions list
- **Clickable recommendation cards** — each card auto-fills the medicine name and triggers a full analysis

CSS: 100% inline, no external assets. Responsive (mobile-friendly grid collapse). Semantic color coding.

### `core/chat.py` — Streaming Chat Assistant

Thin wrapper over `core.llm.chat_stream()`. Functions:

- `ask(query, history, current_medicine)` — non-streaming, for backward compatibility
- `ask_stream(query, history, current_medicine)` — streaming generator for Gradio `Chatbot`

System prompt: pharmacist assistant identity, medical disclaimer, emergency triage ("chest pain → call emergency"), references current medicine context.

### `core/pharmacy.py` — Real Pharmacy Finder

Finds actual pharmacies using OpenStreetMap (keyless):

1. **Geocode**: Nominatim converts city/area → lat/lon
2. **Search**: Overpass API queries `amenity=pharmacy` within 3km
   - Multiple mirrors: `overpass-api.de` → `overpass.kumi.systems` → `maps.mail.ru`
3. **Fallback**: Nominatim POI search (keyword "pharmacy, area, city")
4. **Render**: Folium map with user marker (red) + pharmacy markers (green) with name, address, distance, phone, hours

### `core/pdf.py` — PDF Export

Generates a clean, ASCII-safe PDF from the analysis dict using `fpdf`. Uses built-in Helvetica font (no external font files needed on HF Spaces). Sections mirror the HTML report for consistency. Saved to workspace directory (e.g. `Paracetamol.pdf`) so Gradio can serve it for download.

---

## Data Flow

### Medicine Analysis (Flow 1)

```
User input (text/photo/URL/voice)
    │
    ▼
identify.py: from_text() / from_image() / from_url()
    │
    ▼  "Paracetamol"
analyze.py: analyze(name, patient_ctx)
    │
    ├── grounding.py: gather_grounding("paracetamol")
    │       │
    │       ├── rxnorm_lookup → {rxcui: "161", canonical: "Acetaminophen"}
    │       ├── openfda_lookup → {active_ingredient: "Acetaminophen", dosage: "...", warnings: [...]}
    │       └── wikipedia_lookup → "Paracetamol is an analgesic..."
    │
    ├── Build prompt: system + grounding_as_text + patient_context + JSON schema
    │
    ├── llm.py: chat_json(messages)
    │       │
    │       ├── Gemini 3.5 Flash (primary) → returns JSON string
    │       └── OpenRouter (fallback, if Gemini fails)
    │
    ├── schemas.py: normalize_analysis(raw_json) → guaranteed complete dict
    │
    └── return (analysis_dict, grounding_dict, error_string)
    │
    ▼
renderer.py: render_report(analysis_dict)
    │
    ├── hero_card, red_flag_alert, stat_cards, overview_card,
    │   dosage_card, side_effects_card, interactions_card,
    │   precautions_card, alternatives_card, price_card
    │
    └── → HTML string (with inline CSS)
    │
    ▼
app.py: yield to gr.HTML → rendered in browser
pdf.py: generate_pdf(analysis_dict) → .pdf file → gr.File download
```

### Symptom Analysis (Flow 2)

```
User describes symptoms
    │
    ▼
symptoms.py: analyze_symptoms(description, duration, severity, age, conditions)
    │
    ├── Build medical triage prompt (system + patient context + symptom schema)
    │
    ├── llm.py: chat_json(messages) → Gemini → parsed dict
    │
    ├── _normalize(raw) → guaranteed structure
    │
    └── return recommendation dict
    │
    ▼
renderer.py: render_symptom_analysis(data)
    │
    ├── Emergency alert (if flagged)
    ├── Symptom summary hero
    ├── Possible conditions
    ├── Clickable recommendation cards (with onclick JS)
    ├── Self-care tips
    └── Red-flag warnings
    │
    ▼
app.py: yield to gr.HTML
User clicks a card → JS fills medicine name + triggers Flow 1
```

---

## Multi-Provider Strategy

### Why Two Providers?

Free-tier LLM APIs have rate limits. Using TWO providers ensures the app stays responsive even when one is rate-limited.

| Provider | Model | Free Limit | Role |
|----------|-------|-----------|------|
| **Google Gemini** | `gemini-3.5-flash` | ~15 RPM / ~1500 RPD | **Primary** — all analysis, chat, image recognition |
| **OpenRouter** | 4-model chain | Tight per-model limits | **Fallback** — kicks in when Gemini is unavailable |

### Request Flow

```
chat() called
    │
    ├── Gemini available? (not blacklisted, has key)
    │       │
    │       ├── YES → call Gemini
    │       │       ├── 200 OK → return response, reset failure counter
    │       │       └── 429 → record failure. 3 failures → blacklist 60s
    │       │
    │       └── NO (blacklisted or no key)
    │
    ├── OpenRouter available?
    │       │
    │       ├── YES → try model 1 → model 2 → model 3 → model 4
    │       │       └── Each 429 → retry next model
    │       │       └── All fail → RuntimeError
    │       │
    │       └── NO → RuntimeError
    │
    └── RuntimeError → falls back to grounded-only report
```

### Circuit Breaker

```
Provider returns 429:
    failure_count[provider] += 1
    if failure_count >= 3:
        blacklist_until[provider] = now + 60 seconds

Provider returns 200:
    failure_count[provider] = 0  (reset)
```

### TTL Cache

`chat()` caches responses with a 6-hour TTL. Cache key = hash of (model, messages, temperature, json_mode). This prevents redundant API calls for the same medicine query.

---

## Grounding Process

MediFindX never relies solely on the LLM's training data. Every analysis is **grounded** in verified, keyless public APIs:

### 1. RxNorm (rxnav.nlm.nih.gov)

**Purpose**: Get the stable U.S. National Library of Medicine drug identifier (RxCUI).

```
Query: "paracetamol"
  → rxcui.json?name=acetaminophen  (IN→US alias)
  → RxCUI: 161
  → Canonical name: Acetaminophen
```

The RxCUI is a universal identifier used across medical systems. If the API is down, this step is skipped silently — the FDA and Wikipedia layers still provide value.

### 2. openFDA (api.fda.gov)

**Purpose**: Official FDA drug label — the gold standard for drug facts.

```
Query: generic_name:acetaminophen
  → FDA label results:
    - Active ingredient: Acetaminophen 500 mg
    - Brand names: Pain Reliever Extra Strength, Tylenol
    - Purpose: Pain reliever/fever reducer
    - Indications: headache, cold, backache, arthritis, toothache
    - Dosage: 2 gelcaps every 6 hours, max 6 in 24 hours
    - Warnings: Liver warning, allergy alert, do not use with other acetaminophen
```

These facts are injected into the LLM prompt as **verified sources** — the LLM must not contradict them.

### 3. Wikipedia (en.wikipedia.org)

**Purpose**: Plain-language overview for context.

```
Query: /api/rest_v1/page/summary/Paracetamol
  → Extract: "Paracetamol, or acetaminophen, is an analgesic and antipyretic agent..."
```

Provides the "what is this" context that the LLM expands upon. Falls back to BS4 scraping of the first paragraph if the REST API fails.

### IN → US Name Mapping

openFDA uses U.S. generic drug names. A hardcoded alias table maps common Indian brand/generic names:

| Indian Name | US FDA Name |
|-------------|-------------|
| Paracetamol, Crocin, Dolo, Calpol | Acetaminophen |
| Brufen | Ibuprofen |
| Disprin | Aspirin |

---

## UI Layout

MediFindX uses **Gradio 6** with a single-page, vertical-flow design:

```
┌──────────────────────────────────────────┐
│            MediFindX                      │
│   AI medicine info & symptom assistant   │
├──────────────────────────────────────────┤
│  ◉ I know the medicine  ○ I have symptoms│  ← mode toggle (Radio)
├──────────────────────────────────────────┤
│  [Medicine name input box]               │  ← text / image / voice / URL
│  [Quick chips: Paracetamol | Crocin...]  │
│  [Personalize ▸ (age, weight, etc.)]     │
│  [Analyze Medicine button]               │
├──────────────────────────────────────────┤
│  ... or Symptom description textarea ... │  ← symptom mode (toggled)
│  ... Duration, severity, age ...         │
│  [Check Symptoms button]                 │
├──────────────────────────────────────────┤
│  [Progress animation: Identify → Ground →│  ← 4-step progress
│   Analyze → Render]                      │
├──────────────────────────────────────────┤
│  ┌─ Hero: Medicine Name  OTC  High ──┐  │
│  │  Stat row: Dose | Price | Alts   │   │  ← rendered HTML
│  │  Overview | Dosage | Side Effects│   │     report
│  │  Interactions table | Alts table │   │
│  │  Price card | Red flags          │   │
│  └──────────────────────────────────┘   │
│  [Download PDF]                           │
├──────────────────────────────────────────┤
│  Find pharmacies: [City] [Area] [Find]   │
│  [Folium map]                             │
├──────────────────────────────────────────┤
│  Ask about this medicine:                │
│  [Chat messages...]                       │
│  [Type question...] [Send]                │
└──────────────────────────────────────────┘
```

### CSS Theme
- Primary: Teal (`#0d9488`) — medical, calming
- Symptom mode: Purple (`#7c3aed`) — distinct visual
- Severity colors: Green (mild/safe), Amber (moderate/warning), Red (severe/danger)
- Cards: White with subtle shadows, 14px border-radius
- Responsive: Grid collapses on narrow screens
- All CSS inline — no external stylesheets needed

---

## Configuration

### `.env` File

```
GEMINI_API_KEY=your-key-here       # Required — from aistudio.google.com
OPENROUTER_API_KEY=sk-or-v1-xxx    # Required — from openrouter.ai/keys
GROQ_API_KEY=gsk_xxx               # Optional — from console.groq.com/keys
MEDIFINDX_GEMINI_MODEL=gemini-3.5-flash
MEDIFINDX_REGION=IN
MEDIFINDX_CURRENCY=INR
```

### Hugging Face Spaces Secrets

On HF Spaces, `.env` is loaded from Space Secrets. Go to **Settings → Repository secrets** and add each variable as a secret. The app reads them via `config.py` with `load_dotenv()`.

### Without API Keys

The app still works without any keys. It shows a **grounded-only report** using:
- FDA drug labels (dosage, warnings, purpose)
- Wikipedia overview
- RxNorm drug identifier

AI synthesis (personalized dosing, alternatives, price estimates, chat) requires at least one LLM key.

---

## Deployment

### Hugging Face Spaces (free)

1. **Create a Space**: Go to huggingface.co/new-space, choose **Gradio** SDK.
2. **Push this repo**: `git push` to the Space's Git remote.
3. **Set Secrets**: Add `GEMINI_API_KEY` and `OPENROUTER_API_KEY` in Space Settings.
4. **Done**: Spaces auto-installs `requirements.txt` and launches `app.py`.

### Local

```bash
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your real API keys
python app.py
# Open http://127.0.0.1:7860
```

### Requirements (`requirements.txt`)
```
gradio>=4.0.0
requests
beautifulsoup4
geopy
folium
Pillow
fpdf
python-dotenv
cachetools
pytest
```

No heavy ML frameworks (no PyTorch, no Transformers). All LLM calls go through HTTP APIs. Cold start on HF Spaces is fast (~15s).

---

## How to Extend

### Adding a new LLM provider

1. Add the key to `config.py`: `NEW_API_KEY = os.getenv("NEW_API_KEY", "").strip()`
2. Add a provider function in `core/llm.py` similar to `_gemini_call`:
   ```python
   def _new_provider_call(messages, ...):
       url = "https://api.newprovider.com/v1/chat/completions"
       headers = {"Authorization": f"Bearer {config.NEW_API_KEY}", ...}
       body = {"model": ..., "messages": messages, ...}
       resp = requests.post(url, headers=headers, json=body, ...)
       return _handle_response(resp, "newprovider", stream)
   ```
3. Add it to the `chat()` function's provider chain.

### Adding a new grounding source

1. Add a lookup function in `core/grounding.py`:
   ```python
   def new_source_lookup(name: str) -> Dict:
       ...
   ```
2. Call it in `gather_grounding()`.
3. Add its output to `grounding_as_text()`.

### Adding a new medicine data field

1. Add the field to `EMPTY` dict in `core/schemas.py`.
2. Add it to `SCHEMA_PROMPT` in `core/analyze.py`.
3. Add rendering in `core/renderer.py` (new card function).
4. Add it to `_grounded()` fallback in `core/analyze.py`.
5. Add PDF section in `core/pdf.py`.

### Changing the LLM prompts

All prompts are in:
- `core/analyze.py` — `SYSTEM_PROMPT` and `SCHEMA_PROMPT`
- `core/symptoms.py` — `SYSTEM` and `SCHEMA`
- `core/chat.py` — `CHAT_SYSTEM`

Edit these strings to change the agent's behavior and tone.

---

## File Index

| File | Purpose | Lines |
|------|---------|-------|
| `app.py` | Gradio UI — dual-mode single page | ~220 |
| `config.py` | Environment config, provider settings | ~50 |
| `core/llm.py` | Multi-provider LLM client | ~170 |
| `core/identify.py` | Medicine name resolution | ~90 |
| `core/analyze.py` | Full medicine analysis pipeline | ~130 |
| `core/symptoms.py` | Symptom → medicine recommendations | ~100 |
| `core/chat.py` | Streaming chat assistant | ~50 |
| `core/grounding.py` | RxNorm + openFDA + Wikipedia | ~150 |
| `core/schemas.py` | JSON schema + normalization | ~90 |
| `core/renderer.py` | JSON → HTML cards + PDF | ~340 |
| `core/pharmacy.py` | Real pharmacy finder (OSM) | ~130 |
| `core/pdf.py` | PDF export (fpdf) | ~110 |
| `.env.example` | Environment template | ~20 |
| `requirements.txt` | Python dependencies | ~10 |
| `tests/test_agents.py` | Keyless-safe tests | ~90 |
