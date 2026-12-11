FoodVerse AI – Multimodal Food Intelligence Agent

FoodVerse AI is an AI-powered application that analyzes food, estimates nutrition, detects freshness, monitors hygiene, suggests recipes, and creates personalized meal plans.

Features

- Food Recognition: Identify food and estimate calories and nutrients.
- Freshness Detection: Analyze visible signs of food spoilage.
- Hygiene Monitoring: Review food preparation images and videos.
- Smart Kitchen Assistant: Get recipes and cooking instructions.
- Personalized Meal Planner: Generate meal plans based on dietary preferences.
- Audio Assistant: Process uploaded audio.
- Demo Mode: Explore sample features without an API key.
- Gemini AI Mode: Use Gemini for AI-powered analysis with a valid API key.

Technologies Used

- Python
- Streamlit
- Google Gemini API
- OpenCV
- Pillow
- Pandas

Installation

1. Download and extract the project.
2. Open the project folder in VS Code.
3. Open the terminal and run:

py -3.14 -m venv .venv

4. Activate the environment:

Windows PowerShell:

.\.venv\Scripts\Activate.ps1

5. Install dependencies:

python -m pip install -r requirements.txt

Run the Application

python -m streamlit run app.py

The application will open in your browser.

AI Configuration

- Select Demo Mode to explore sample outputs without an API key.
- Select Gemini AI Mode and enter a valid Gemini API key for real AI analysis.

Never upload your API key to GitHub.

Project Structure

FoodVerse_AI_Streamlit/
│
├── app.py
├── requirements.txt
├── README.md
├── .env.example
│
└── foodverse/
    ├── _init_.py
    ├── ai.py
    └── analysis.py

Disclaimer

Nutrition values are estimates. Image-based freshness and hygiene checks cannot guarantee food safety or detect harmful microorganisms. Always follow proper food safety practices.

Author

FoodVerse AI – Multimodal Food Intelligence Agent
