# How MediFindX Works

## Overview
MediFindX is a modular, multi-agent app for medicine/product info, price comparison, and pharmacy location. It runs on Hugging Face Spaces using Gradio.

## Flow
1. **Input:** Upload/capture an image, type, or speak the medicine/product name.
2. **OCR & Classification (Agent A):** Extracts and cleans the name from image/text.
3. **Info Retrieval (Agent B):** Fetches trusted info (description, dosage, side effects).
4. **Price Comparison (Agent C):** Gets live prices from multiple platforms.
5. **Alternatives (Agent D):** Suggests cheaper/generic/herbal/brand options.
6. **Location (Agent F):** Finds and maps nearby pharmacies.
7. **Dosing (Agent G):** Provides age/weight-specific dosing info.
8. **FAQ/Symptom (Agent H):** Answers questions or checks symptoms.
9. **Aggregator (Agent I):** Merges all results into a summary dashboard.

## Error Handling
- Each agent has robust error handling and fallback logic.
- If a step fails, a user-friendly message is shown and the app continues.
- All user uploads are auto-deleted after processing.

## Privacy
- No user data is stored or logged.
- The app is for demo/education only. Not for medical emergencies.

## Architecture Diagram
```
[User Input] -> [Agent A] -> [Agent B/C/D/G/H] -> [Agent F] -> [Agent I] -> [Dashboard]
```

## Extending
- Add new agents by following the modular template.
- Integrate more APIs or LLMs as needed.