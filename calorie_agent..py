import os
import google.generativeai as genai
from typing import List
from pydantic import BaseModel

# 1. Configuration
genai.configure(api_key=os.environ["API_KEY"])

# 2. Define structured output schema
class NutritionResponse(BaseModel):
    calories: float
    protein: float
    carbs: float
    fats: float
    ingredients: List[str]
    confidence: float
    explanation: str

# 3. Initialize model
model = genai.GenerativeModel(
    model_name="gemini-1.5-flash", # or latest preview
    system_instruction="You are a nutritionist AI agent. Analyze meals for macros."
)

def analyze_meal(input_data, is_image=False):
    # Use standard generate_content
    # For JSON output, use response_mime_type="application/json"
    response = model.generate_content(
        input_data,
        generation_config={
            "response_mime_type": "application/json",
            "response_schema": NutritionResponse.model_json_schema(),
        }
    )
    return response.text

# Example usage:
# result = analyze_meal("A bowl of oatmeal with blueberries and honey")
# print(result)