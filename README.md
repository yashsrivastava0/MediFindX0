# MediFindX

A modular, multi-agent medicine/product info and price finder for Hugging Face Spaces, built with Gradio.

## Features
- Upload/capture image for medicine/product scanning (OCR)
- Text and voice input (Whisper ASR)
- Info retrieval, price comparison, alternatives, dosing, symptom checker
- Map-based nearest pharmacy finder
- PDF export, tooltips, privacy banner, and more

## Agent Architecture
| Agent | Role | File |
|-------|------|------|
| A | OCR & Classification | agents/agent_a_ocr_classify.py |
| B | Info Retrieval | agents/agent_b_info_retrieval.py |
| C | Price Finder | agents/agent_c_price_finder.py |
| D | Alternative Suggest | agents/agent_d_alternative_suggest.py |
| E | Voice Input | agents/agent_e_voice_input.py |
| F | Location Finder | agents/agent_f_location_finder.py |
| G | Dosing Advisor | agents/agent_g_dosing_advisor.py |
| H | FAQ & Symptom Assistant | agents/agent_h_faq_symptom_assistant.py |
| I | Aggregator | agents/agent_i_aggregator.py |

## Folder Structure
```
med/
├── agents/           # Agent modules (A-I)
├── utils/            # Utilities
├── frontend/         # Gradio UI components
├── data/             # Sample/demo data
├── config/           # Config files
├── tests/            # Unit/integration tests
├── app.py            # Main app entry point
├── requirements.txt  # Dependencies
├── README.md         # This file
├── .gitignore        # Ignore venv, cache, etc.
```

## Quick Start
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Run the app:
   ```bash
   python app.py
   ```
3. Open the Gradio link in your browser.

## Hugging Face Spaces Deployment
- Push the repo to your Hugging Face Space.
- Set your API keys in a `.env` file (see example in repo).
- Spaces will auto-install from `requirements.txt` and run `app.py`.

## Troubleshooting & FAQ
- **OCR not working?** Make sure Tesseract is installed and in your PATH.
- **Voice input slow?** Whisper runs locally; use smaller models for speed.
- **API errors?** Check your `.env` keys and internet connection.
- **Want to add more agents?** Copy the agent template and register in `app.py`.

## License
Open-source, for educational/demo use only.