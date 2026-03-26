import os
import google.generativeai as genai

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    raise EnvironmentError("GEMINI_API_KEY environment variable is not set")

genai.configure(api_key=api_key)

for model in genai.list_models():
    print(model.name)
