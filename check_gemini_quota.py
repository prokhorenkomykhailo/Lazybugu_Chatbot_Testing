#!/usr/bin/env python3
"""
Script to check Gemini API quota and test if the API is working
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add parent directory to path to import from main
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'Lazybugu_Chatbot_Backend_FastAPI', 'src'))

import google.generativeai as genai

# Get API key
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    print("❌ ERROR: GOOGLE_API_KEY not found in .env file")
    sys.exit(1)

print("="*60)
print("🔍 GEMINI API QUOTA & STATUS CHECK")
print("="*60)
print(f"\n✅ API Key found (last 4 chars): ...{GOOGLE_API_KEY[-4:]}")

# Configure Gemini
genai.configure(api_key=GOOGLE_API_KEY)

# Test 1: List available models
print("\n" + "="*60)
print("📋 Available Models:")
print("="*60)
try:
    models = genai.list_models()
    model_count = 0
    for model in models:
        if 'generateContent' in model.supported_generation_methods:
            print(f"   ✓ {model.name}")
            model_count += 1
            if model_count >= 5:  # Limit to first 5
                break
    if model_count == 0:
        print("   ⚠️  No models available for content generation")
except Exception as e:
    print(f"   ❌ Error listing models: {str(e)}")

# Test 2: Try a simple generation
print("\n" + "="*60)
print("🧪 Testing Simple Generation:")
print("="*60)
try:
    model = genai.GenerativeModel('gemini-2.0-flash-lite')
    response = model.generate_content("Say 'Hello, API is working!'")
    print(f"   ✅ SUCCESS: {response.text[:100]}")
    print(f"\n   📊 Token Usage Info:")
    if hasattr(response, 'usage_metadata'):
        print(f"      Prompt tokens: {response.usage_metadata.prompt_token_count if hasattr(response.usage_metadata, 'prompt_token_count') else 'N/A'}")
        print(f"      Response tokens: {response.usage_metadata.candidates_token_count if hasattr(response.usage_metadata, 'candidates_token_count') else 'N/A'}")
        print(f"      Total tokens: {response.usage_metadata.total_token_count if hasattr(response.usage_metadata, 'total_token_count') else 'N/A'}")
    else:
        print("      Token usage info not available")
except Exception as e:
    error_msg = str(e).lower()
    print(f"   ❌ GENERATION FAILED")
    print(f"   Error Type: {type(e).__name__}")
    print(f"   Error Message: {str(e)}")
    
    if "quota" in error_msg or "rate limit" in error_msg or "429" in error_msg:
        print(f"\n   ⚠️  QUOTA/RATE LIMIT ISSUE DETECTED!")
        print(f"   You have exceeded your API quota or rate limit.")
        print(f"\n   📝 Next Steps:")
        print(f"   1. Check your quota at: https://aistudio.google.com/app/apikey")
        print(f"   2. View usage at: https://console.cloud.google.com/apis/api/generativelanguage.googleapis.com/quotas")
        print(f"   3. Wait 1-60 minutes (depending on limit type)")
        print(f"   4. Consider upgrading to a paid plan if needed")
    elif "api key" in error_msg or "authentication" in error_msg or "401" in error_msg:
        print(f"\n   ⚠️  API KEY ISSUE DETECTED!")
        print(f"   Your API key might be invalid, expired, or not enabled.")
        print(f"\n   📝 Next Steps:")
        print(f"   1. Verify API key at: https://aistudio.google.com/app/apikey")
        print(f"   2. Make sure Generative Language API is enabled")
        print(f"   3. Check if API key has proper permissions")
    elif "model" in error_msg and "not found" in error_msg:
        print(f"\n   ⚠️  MODEL ACCESS ISSUE!")
        print(f"   The model might not be available for your account.")

# Test 3: Try with your actual model
print("\n" + "="*60)
print("🧪 Testing Your Configured Model:")
print("="*60)
GEMINI_MODEL = "models/gemini-2.5-pro-preview-03-25"
print(f"   Model: {GEMINI_MODEL}")
try:
    model = genai.GenerativeModel(GEMINI_MODEL)
    response = model.generate_content("Say 'Model is working!'")
    print(f"   ✅ SUCCESS: {response.text[:100]}")
except Exception as e:
    print(f"   ❌ FAILED: {str(e)}")
    print(f"   Try using a different model like 'gemini-2.0-flash-lite' or 'gemini-1.5-pro'")

print("\n" + "="*60)
print("📊 SUMMARY")
print("="*60)
print("""
If you're seeing quota/rate limit errors:

FREE TIER LIMITS (as of 2024):
- 15 requests per minute (RPM)
- 1 million tokens per minute (TPM)
- 1,500 requests per day

SOLUTIONS:
1. Wait a few minutes between requests
2. Reduce request frequency
3. Upgrade to paid tier: https://ai.google.dev/pricing
4. Use caching to reduce API calls
5. Switch to a lighter model (gemini-2.0-flash-lite)

Check your current usage and quotas at:
https://console.cloud.google.com/apis/api/generativelanguage.googleapis.com/quotas
""")
print("="*60)

