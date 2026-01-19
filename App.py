import streamlit as st
import os
from google import genai
from pydantic import BaseModel
from typing import List
from PIL import Image

# 1. Page Configuration
st.set_page_config(page_title="MealAI Agent", page_icon="🥗", layout="wide")

# 2. API Key Management
# We check environment variables first, then fallback to a sidebar input
api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("API_KEY")

with st.sidebar:
    st.header("⚙️ Settings")
    if not api_key:
        st.warning("No API Key detected in environment.")
        api_key = st.text_input("Enter Gemini API Key", type="password", help="Get your key at ai.google.dev")
        if api_key:
            st.success("Key accepted for this session!")
    else:
        st.success("API Key detected from environment")

    #st.divider()
    #st.info("Tip: Run in terminal using: \n `streamlit run app.py`")

# 3. Guard Clause
if not api_key:
    st.error("### 🔑 API Key Required")
    st.markdown("""
    To use the Calorie Agent, you need an API key from Google AI Studio.
    1. Go to [ai.google.dev](https://aistudio.google.com/app/apikey)
    2. Create a free API Key.
    3. Paste it into the sidebar on the left.
    """)
    st.stop()

# 4. Initialize Gemini Client
client = genai.Client(api_key=api_key)


# 5. Define Data Schema
class NutritionResponse(BaseModel):
    calories: float
    protein: float
    carbs: float
    fats: float
    ingredients: List[str]
    confidence: float
    explanation: str


# 6. UI Layout
st.title("🥗 MealAI Calorie Agent")
#st.markdown("Your personal AI nutritionist powered by Gemini 3 Flash.")

col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("Input")
    input_mode = st.radio("Mode", ["Describe Meal", "Upload Photo"], horizontal=True)

    prompt = ""
    image_input = None

    if input_mode == "Describe Meal":
        prompt = st.text_area("What did you eat?", height=150,
                              placeholder="Example: A medium bowl of pasta with tomato sauce and two meatballs...")
    else:
        uploaded_file = st.file_uploader("Choose a photo", type=["jpg", "jpeg", "png"])
        if uploaded_file:
            image_input = Image.open(uploaded_file)
            st.image(image_input, caption="Meal Image", use_container_width=True)
            prompt = "Analyze the calories and nutrition in this food photo."

    analyze_btn = st.button("Calculate Nutrition 🚀", use_container_width=True, type="primary")

with col2:
    st.subheader("Results")
    if analyze_btn and prompt:
        with st.spinner("Analyzing..."):
            try:
                contents = [prompt]
                if image_input:
                    contents.append(image_input)

                response = client.models.generate_content(
                    model='gemini-3-flash-preview',
                    contents=contents,
                    config={
                        'response_mime_type': 'application/json',
                        'response_schema': NutritionResponse,
                        'system_instruction': 'You are a professional nutrition expert.'
                    }
                )

                res = response.parsed

                # Metrics Display
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Calories", f"{res.calories}")
                m2.metric("Protein", f"{res.protein}g")
                m3.metric("Carbs", f"{res.carbs}g")
                m4.metric("Fats", f"{res.fats}g")

                st.success(f"**AI Insight:** {res.explanation}")
                st.write("**Ingredients:** " + ", ".join(res.ingredients))
                st.progress(res.confidence, text=f"Confidence: {int(res.confidence * 100)}%")

            except Exception as e:
                st.error(f"Error: {e}")
    else:
        st.info("Provide meal info on the left to see the magic happen.")