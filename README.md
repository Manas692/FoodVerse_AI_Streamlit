# FoodVerse AI — Streamlit

## Features
- Food image recognition and estimated nutrition (Gemini mode)
- Visible freshness observations and food-handling reminders
- Kitchen hygiene review from an image or sampled video frames
- Ingredient-based recipe assistant
- Illustrative 7-day meal planning
- Audio transcription (Gemini mode)
- Local session activity list

## Windows / VS Code setup
Open this folder in VS Code, open Terminal → New Terminal, then run:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

If Python 3.14 dependency wheels are unavailable on your computer, install Python 3.11 and replace the first command with `py -3.11 -m venv .venv`.

## AI modes
- **Demo Mode**: no API key, account or model download required. Outputs are illustrative samples and do not analyze uploaded images/audio. Video frames can be extracted locally but are not AI-reviewed.
- **Gemini AI**: enter a valid Google AI Studio API key in the sidebar. The default model is `gemini-2.5-flash`. You can optionally create `.env` from `.env.example` and set `GEMINI_API_KEY`. Keep `.env` private and never upload it to GitHub.

## Important limitations
Nutrition values are estimates. Images cannot establish that food is microbiologically safe or detect toxins. Hygiene review is not a legal inspection or certification. Meal planning is educational and not medical advice.

http://localhost:8501
