import os
import sys
from google import genai
from pydantic import BaseModel
from typing import List

# =========================================================
# 🛠️ PYCHARM SETUP INSTRUCTIONS
# =========================================================
# 1. Click 'Run' -> 'Edit Configurations...'
# 2. Find 'Environment variables' field.
# 3. Add: GEMINI_API_KEY=your_key_here
# 4. In PyCharm Terminal run: pip install google-genai pydantic
# =========================================================

API_KEY = os.environ.get("GEMINI_API_KEY")

#if not API_KEY:
#    print("
#" + "!"*50)
#    print("❌ ERROR: API KEY NOT FOUND")
#    print("!"*50)
#    print("PyCharm Troubleshooting:")
#    print("1. Go to the top menu: Run > Edit Configurations...")
#    print("2. In the 'Environment variables' box, add:")
#    print("   GEMINI_API_KEY=your_actual_key_here")
#    print("3. Click Apply and Restart your script.")
#    print("!"*50 + "
#")
 #   sys.exit(1)

# Initialize the NEW Gemini Client (Solves the FutureWarning)
client = genai.Client(api_key=API_KEY)

class NutritionResponse(BaseModel):
    calories: float
    protein: float
    carbs: float
    fats: float
    ingredients: List[str]
    confidence: float
    explanation: str

def analyze_meal(meal_description: str):
    """Calculates calories using Gemini 3 Flash."""
    try:
        response = client.models.generate_content(
            model='gemini-3-flash-preview',
            contents=meal_description,
            config={
                'response_mime_type': 'application/json',
                'response_schema': NutritionResponse,
            }
        )
        return response.text
    except Exception as e:
        return f"API Error: {str(e)}"

if __name__ == "__main__":
    meal = "A burger with fries and a large soda"
    print(f"🚀 Analyzing: {meal}")
    result = analyze_meal(meal)
    print("--- NUTRITION DATA ---")
    print(result)