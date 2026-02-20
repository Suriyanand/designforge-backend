"""
Test script to verify Gemini API access and list available models
"""
import google.generativeai as genai
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Configure API
api_key = os.getenv('GEMINI_API_KEY')
print(f"🔑 Using API key: {api_key[:10]}...")

genai.configure(api_key=api_key)

print("\n📋 Available models:")
print("-" * 60)

try:
    for model in genai.list_models():
        if 'generateContent' in model.supported_generation_methods:
            print(f"✓ {model.name}")
            print(f"  Display name: {model.display_name}")
            print(f"  Description: {model.description[:100]}...")
            print()
except Exception as e:
    print(f"❌ Error listing models: {e}")
    print("\n🔍 Troubleshooting:")
    print("1. Check your API key is correct")
    print("2. Visit: https://aistudio.google.com/app/apikey")
    print("3. Create a new API key if needed")
    print("4. Make sure you're using Google AI Studio (not Vertex AI)")