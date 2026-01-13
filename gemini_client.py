import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

class GeminiClient:
    def __init__(self):
        print("Initializing Gemini Client with model ", os.getenv("GEMINI_MODEL"))
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.model = os.getenv("GEMINI_MODEL")
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel(self.model)

    def get_model(self):
        return self.model

    

    def generate_text(self, prompt):
        response = self.model.generate_content(prompt)
        return response.text
        
    def generate_from_file(self, prompt):
        response = self.model.generate_content(prompt)
        return response.text