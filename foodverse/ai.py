import base64
import mimetypes
import os

try:
    from google import genai
    from google.genai import types
except ImportError:
    genai = None
    types = None

DEMO_KEY = "__FOODVERSE_DEMO_MODE__"
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")


def _client(api_key):
    if not api_key or api_key == DEMO_KEY:
        raise ValueError("A valid Gemini API key is required for Gemini mode.")
    return genai.Client(api_key=api_key)


def _demo(prompt, kind="text"):
    p = (prompt or "").lower()
    if kind == "audio":
        return ("DEMO MODE — SAMPLE ONLY\n\n"
                "Example transcript: ‘I have rice, tomatoes and onions. Please suggest a healthy dinner.’\n\n"
                "This is placeholder text. No audio was uploaded to an AI service or actually transcribed.")
    if any(w in p for w in ("freshness", "spoilage", "visible signs", "storage duration")):
        return ("**DEMO MODE — SAMPLE ONLY**\n\n"
                "Example result: The sample image might show slight surface discoloration. This is not an analysis of your uploaded image.\n\n"
                "Check smell, texture, expiry date and storage history. An image cannot detect bacteria or toxins. When in doubt, discard the food.")
    if any(w in p for w in ("hygiene", "kitchen", "protective clothing", "work-surface")):
        return ("**DEMO MODE — SAMPLE ONLY**\n\n"
                "Example observations: keep preparation surfaces clean, separate raw and ready-to-eat foods, wash hands, and use suitable hair restraints. This is not an analysis of uploaded media or an official inspection.")
    if any(w in p for w in ("recipe", "ingredients available", "create one practical")):
        return ("**DEMO MODE — SAMPLE RECIPE**\n\n"
                "### Vegetable rice bowl\n"
                "1. Cook rice until tender.\n2. Sauté onion and tomato in a little oil.\n3. Add available vegetables and cook thoroughly.\n4. Mix with rice and season to taste.\n\n"
                "Adjust ingredients to what you actually have. Check allergens and estimate nutrition from real portions.")
    if any(w in p for w in ("7-day", "7 day", "meal plan", "monday-sunday")):
        return ("**DEMO MODE — SAMPLE ONLY**\n\n"
                "| Day | Breakfast | Lunch | Dinner |\n|---|---|---|---|\n"
                "| Monday | Oats and fruit | Dal, rice, salad | Vegetable roti |\n"
                "| Tuesday | Idli and sambar | Rajma rice | Paneer and roti |\n"
                "| Wednesday | Poha | Chana and roti | Vegetable khichdi |\n\n"
                "This is a short illustrative sample, not a personalized nutrition prescription.")
    return ("**DEMO MODE — SAMPLE ONLY**\n\n"
            "Example food result: Vegetable biryani (illustrative sample).\n"
            "Nutrition depends on recipe and portion size; no uploaded image or personal data was analyzed.\n\n"
            "Switch to Gemini AI and add a valid API key for real AI-generated analysis.")


def _image_part(image):
    if isinstance(image, str) and image.startswith("data:"):
        header, encoded = image.split(",", 1)
        mime_type = header[5:].split(";", 1)[0] or "image/jpeg"
        raw = base64.b64decode(encoded)
    elif hasattr(image, "getvalue"):
        raw = image.getvalue()
        mime_type = getattr(image, "type", None) or "image/jpeg"
    elif hasattr(image, "read"):
        raw = image.read()
        mime_type = getattr(image, "type", None) or "image/jpeg"
    else:
        raw, mime_type = image, "image/jpeg"
    return types.Part.from_bytes(data=raw, mime_type=mime_type)


def ask_text(key, prompt):
    if key == DEMO_KEY:
        return _demo(prompt)
    if not key:
        return "Add a Gemini API key in the sidebar, or select Demo Mode."
    try:
        response = _client(key).models.generate_content(
            model=MODEL_NAME,
            contents=("You are FoodVerse AI, a careful food and cooking assistant. "
                      "Be transparent about uncertainty. Never diagnose medical conditions.\n\n" + prompt),
        )
        return response.text or "Gemini returned an empty response. Please try again."
    except Exception as exc:
        return f"**Gemini request failed:** {exc}\n\nCheck the API key, internet connection, model availability and usage limits."


def ask_image(key, image, prompt):
    if key == DEMO_KEY:
        return _demo(prompt, "image")
    if not key:
        return "Add a Gemini API key in the sidebar, or select Demo Mode."
    try:
        response = _client(key).models.generate_content(
            model=MODEL_NAME,
            contents=[prompt, _image_part(image)],
        )
        return response.text or "Gemini returned an empty image-analysis response."
    except Exception as exc:
        return f"**Image analysis failed:** {exc}\n\nCheck the API key, internet connection, image format and model availability."


def transcribe_audio(key, audio):
    if key == DEMO_KEY:
        return _demo("audio transcription", "audio")
    if not key:
        return "Add a Gemini API key in the sidebar, or select Demo Mode."
    try:
        raw = audio.getvalue() if hasattr(audio, "getvalue") else audio.read()
        mime_type = (getattr(audio, "type", None)
                     or mimetypes.guess_type(getattr(audio, "name", ""))[0]
                     or "audio/wav")
        response = _client(key).models.generate_content(
            model=MODEL_NAME,
            contents=["Transcribe the spoken words accurately. Return only the transcript. Mark unclear words rather than inventing them.",
                      types.Part.from_bytes(data=raw, mime_type=mime_type)],
        )
        return response.text or "Gemini did not return a transcript. Try another supported audio file."
    except Exception as exc:
        return f"Audio transcription failed: {exc}. Check the API key, audio format and model availability."
