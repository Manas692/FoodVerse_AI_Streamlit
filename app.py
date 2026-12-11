import streamlit as st
from pathlib import Path
from PIL import Image
import pandas as pd
import json
import os
from dotenv import load_dotenv

from foodverse.ai import DEMO_KEY, ask_text, ask_image, transcribe_audio
from foodverse.analysis import extract_video_frames, image_to_data_url

load_dotenv()
st.set_page_config(page_title="FoodVerse AI", page_icon="🥗", layout="wide")

st.markdown("""
<style>
.stApp {background: #0d1117; color: #f1f5f9;}
[data-testid="stSidebar"] {background: #151c27;}
.block-container {padding-top: 1.5rem; max-width: 1450px;}
.hero {padding: 1.4rem 1.6rem; border: 1px solid #293548; border-radius: 18px;
       background: linear-gradient(120deg,#18283b,#17251f);}
.hero h1 {margin:0; color:#f8fafc;}
.hero p {color:#b8c7d9; margin:.4rem 0 0;}
.small-muted {color:#aab7c7;font-size:.9rem;}
div[data-testid="stMetric"] {background:#172231;padding:14px;border-radius:12px;border:1px solid #293548;}
</style>
""", unsafe_allow_html=True)

if "history" not in st.session_state:
    st.session_state.history = []

st.sidebar.title("🥗 FoodVerse AI")
st.sidebar.caption("Multimodal Food Intelligence")
page = st.sidebar.radio("Navigate", [
    "Dashboard", "Food Recognition", "Freshness Detector",
    "Hygiene Monitor", "Smart Kitchen", "Meal Planner", "Audio Assistant"
])
st.sidebar.divider()
ai_mode = st.sidebar.radio("AI Mode", ["Demo Mode (no key)", "Gemini AI"], index=0)
if ai_mode == "Demo Mode (no key)":
    api_key = DEMO_KEY
    st.sidebar.info("Demo Mode uses clearly labelled sample responses. It does not analyze your uploaded media.")
else:
    api_key = st.sidebar.text_input("Gemini API key", type="password",
        value=os.getenv("GEMINI_API_KEY", ""), help="Create a key in Google AI Studio. Keep it private.")
    st.sidebar.caption("Your key is used for requests during this session. Never commit it to GitHub.")
    if not api_key:
        st.sidebar.warning("Enter a valid Gemini API key to enable real AI analysis.")

def ai_status():
    if api_key == DEMO_KEY:
        st.info("Demo Mode is active: sample outputs only; uploaded images, videos and audio are not analyzed.")
    elif api_key:
        st.success("Gemini mode selected. Real requests require a valid API key and internet access.")
    else:
        st.warning("Gemini mode selected, but no API key has been entered.")

def image_prompt(image, prompt, context=""):
    if not image:
        st.warning("Upload an image first.")
        return
    with st.spinner("Analyzing image..."):
        result = ask_image(api_key, image, prompt + ("\nAdditional context: " + context if context else ""))
    st.markdown(result)

def result_panel(prompt, context=""):
    with st.spinner("Generating response..."):
        st.markdown(ask_text(api_key, prompt + ("\nUser context: " + context if context else "")))

if page == "Dashboard":
    st.markdown('<div class="hero"><h1>🥗 FoodVerse AI</h1><p>Your multimodal food intelligence workspace — understand meals, assess visible freshness, review kitchen practices, and plan recipes.</p></div>', unsafe_allow_html=True)
    st.write("")
    cols = st.columns(4)
    for c, title, desc in zip(cols,
        ["Food intelligence","Freshness insights","Kitchen hygiene","Meal planning"],
        ["Dish identification and nutrition estimates","Visual freshness observations and safe handling guidance","Review visible practices in images or sampled video frames","Personalized meal ideas and weekly plans"]):
        with c:
            st.markdown("### " + title)
            st.caption(desc)
    st.divider()
    st.subheader("Getting started")
    st.write("Choose a module from the sidebar. Demo Mode works without a key using sample responses. Select Gemini AI and enter a valid API key for real AI analysis.")
    ai_status()
    st.warning("Food images cannot establish microbiological safety or diagnose health conditions. Nutrition values are estimates, not laboratory measurements.")
    if st.session_state.history:
        st.subheader("Recent activity")
        st.write("\n".join("• " + x for x in st.session_state.history[-5:]))

elif page == "Food Recognition":
    st.title("🍲 Food Recognition & Nutrition")
    st.write("Upload a meal photo to identify visible dishes and estimate nutrition.")
    img = st.file_uploader("Upload food image", type=["jpg","jpeg","png"], key="food_img")
    context = st.text_area("Extra context (portion size, ingredients, dietary preferences)", key="food_context")
    if img:
        st.image(img, caption="Uploaded food image", use_container_width=True)
    if st.button("Analyze food", type="primary"):
        if img:
            image_prompt(img, """Identify the visible food and provide: likely dish name, visible ingredients, estimated portion size, calories, protein (g), carbohydrates (g), fat (g), fiber (g), confidence/uncertainty, and practical balanced-eating suggestions. Present nutrition as approximate ranges where uncertain. Do not invent exact precision.""", context)
            st.session_state.history.append("Food image analyzed")
        else: st.warning("Upload an image first.")
    st.caption("Image-based portion and nutrition estimates can be inaccurate. Verify ingredients and portions manually.")

elif page == "Freshness Detector":
    st.title("🥬 Freshness & Spoilage Visual Checker")
    st.write("Review visible signs only; an image cannot detect bacteria, toxins, or hidden spoilage.")
    img = st.file_uploader("Upload food image", type=["jpg","jpeg","png"], key="fresh_img")
    c1,c2 = st.columns(2)
    with c1: duration = st.text_input("How long has it been stored?", placeholder="e.g. 2 days")
    with c2: storage = st.selectbox("Storage condition", ["Refrigerated","Room temperature","Frozen","Unknown"])
    notes = st.text_area("Additional observations (smell, texture, packaging, expiry date)")
    if img: st.image(img, use_container_width=True)
    if st.button("Check visible freshness", type="primary"):
        if img:
            image_prompt(img, """Assess only visible signs. Return: visual category (no obvious visible issue / possible quality decline / visible spoilage indicators / cannot assess), observed visual evidence, uncertainty, and conservative food-safety advice. Never declare food safe to eat from an image. If there is doubt, advise discarding it; follow official storage guidance.""",
                         f"Storage duration: {duration}; storage: {storage}; notes: {notes}")
            st.session_state.history.append("Freshness image reviewed")
        else: st.warning("Upload an image first.")

elif page == "Hygiene Monitor":
    st.title("🧼 Restaurant Hygiene Monitor")
    st.write("Review visible hygiene cues from an image or selected frames of a video.")
    mode = st.radio("Input type", ["Image","Video"], horizontal=True)
    if mode == "Image":
        img = st.file_uploader("Upload kitchen / food-preparation image", type=["jpg","jpeg","png"], key="hyg_img")
        if img: st.image(img, use_container_width=True)
        if st.button("Review hygiene image", type="primary"):
            if img:
                image_prompt(img, """Review visible hygiene indicators only: hand/glove use where visible, hair restraints, work-surface cleanliness, food separation, visible protective clothing, and potential concerns. Give evidence, limitations, and practical corrective actions. Do not claim regulatory compliance or infer unseen behavior.""")
                st.session_state.history.append("Hygiene image reviewed")
            else: st.warning("Upload an image first.")
    else:
        vid = st.file_uploader("Upload kitchen CCTV clip", type=["mp4","mov","avi","mkv"], key="hyg_vid")
        interval = st.slider("Sample interval (seconds)", 1, 15, 3)
        if vid:
            st.video(vid)
        if st.button("Extract and review sample frames", type="primary"):
            if vid:
                with st.spinner("Extracting sample frames..."):
                    frames = extract_video_frames(vid.getvalue(), interval, max_frames=8)
                if not frames:
                    st.error("Could not read video. Try MP4 or AVI.")
                else:
                    st.write(f"Extracted {len(frames)} sample frames.")
                    st.image(frames, caption=[f"Sample {i+1}" for i in range(len(frames))], width=220)
                    if api_key == DEMO_KEY:
                        st.info("Demo Mode: frames were extracted locally, but no frame was analyzed. Switch to Gemini AI for actual visual review.")
                    elif api_key:
                        summaries=[]
                        for i, frame in enumerate(frames):
                            summaries.append(f"Frame {i+1}: " + ask_image(api_key, image_to_data_url(frame), "Describe visible kitchen hygiene cues and concerns briefly. Do not infer what is outside the frame."))
                        st.markdown("### Frame review")
                        st.markdown("\n\n".join(summaries))
                    else:
                        st.info("Frames extracted successfully. Enter a Gemini API key to analyze them.")
                    st.session_state.history.append(f"Hygiene video sampled ({len(frames)} frames)")
            else: st.warning("Upload a video first.")
    st.caption("This is an informational visual review, not an official inspection or certification. Sampling may miss events between frames.")

elif page == "Smart Kitchen":
    st.title("👩‍🍳 Smart Kitchen Assistant")
    ingredients = st.text_area("Ingredients available", placeholder="e.g. rice, tomato, onion, peas, paneer")
    dietary = st.selectbox("Diet preference", ["No preference","Vegetarian","Vegan","Eggetarian","Gluten-free"])
    cuisine = st.text_input("Cuisine preference (optional)", placeholder="e.g. Indian")
    time = st.slider("Available cooking time (minutes)", 10, 120, 30)
    equipment = st.text_input("Available equipment", "Stove, pan")
    if st.button("Generate recipe", type="primary"):
        if ingredients.strip():
            result_panel(f"""Create one practical recipe using as many of these ingredients as suitable: {ingredients}. Diet: {dietary}. Cuisine: {cuisine}. Time: {time} minutes. Equipment: {equipment}. Include recipe name, servings, missing ingredients, prep time, cook time, ordered numbered steps, substitutions, allergen notes, and approximate nutrition per serving. Do not claim ingredients are present if not listed.""")
            st.session_state.history.append("Recipe generated")
        else: st.warning("Enter at least one ingredient.")

elif page == "Meal Planner":
    st.title("📅 Personalized Meal Planner")
    st.write("Educational meal-planning support. This is not medical advice.")
    with st.form("meal_form"):
        c1,c2,c3 = st.columns(3)
        with c1:
            age = st.number_input("Age", 16, 100, 25)
            gender = st.selectbox("Sex (optional)", ["Prefer not to say","Female","Male","Other"])
            height = st.number_input("Height (cm)", 100, 230, 170)
        with c2:
            weight = st.number_input("Weight (kg)", 30, 250, 70)
            activity = st.selectbox("Activity level", ["Sedentary","Light","Moderate","Very active"])
            goal = st.selectbox("Goal", ["Maintain weight","Weight management","Muscle gain","Balanced eating"])
        with c3:
            diet = st.selectbox("Diet type", ["No restriction","Vegetarian","Vegan","Eggetarian","Pescatarian"])
            cuisine = st.text_input("Preferred cuisine", "Indian")
            meals = st.selectbox("Meals per day", [3,4,5], index=2)
        allergies = st.text_input("Allergies / foods to avoid (important)", placeholder="e.g. peanuts, shellfish")
        conditions = st.text_input("Relevant dietary considerations (optional)", placeholder="Do not include private details you do not want processed")
        budget = st.selectbox("Budget", ["Low","Moderate","Flexible"])
        submitted = st.form_submit_button("Generate meal plan", type="primary")
    if submitted:
        prompt = f"""Create a practical 7-day meal plan. Profile: age {age}, sex {gender}, height {height} cm, weight {weight} kg, activity {activity}, goal {goal}, diet {diet}, cuisine {cuisine}, meals/day {meals}, allergies/avoid {allergies}, dietary considerations {conditions}, budget {budget}. Output a daily summary with approximate calories and macros, a clear Monday-Sunday table with breakfast, snacks as applicable, lunch and dinner, approximate portion sizes and estimated nutrition, a shopping list grouped by category, hydration reminders, and realistic adaptation tips. Strictly exclude listed allergies. Do not diagnose, prescribe, or promise weight outcomes. If medical conditions are mentioned, recommend review by a qualified dietitian/clinician."""
        result_panel(prompt)
        st.session_state.history.append("7-day meal plan generated")

elif page == "Audio Assistant":
    st.title("🎙️ Audio Assistant")
    st.write("Upload a short recording for speech transcription and food/kitchen context extraction.")
    audio = st.file_uploader("Upload audio", type=["wav","mp3","m4a","ogg","webm"], key="audio_file")
    if audio:
        st.audio(audio)
    if st.button("Transcribe audio", type="primary"):
        if audio:
            with st.spinner("Transcribing audio..."):
                transcript = transcribe_audio(api_key, audio)
            st.text_area("Transcript / result", transcript, height=220)
            st.session_state.history.append("Audio transcribed")
        else: st.warning("Upload an audio file first.")
    st.caption("Audio transcription requires a valid Gemini API key and internet access. No continuous microphone monitoring is performed.")
