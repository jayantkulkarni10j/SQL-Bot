import os
from dotenv import load_dotenv

# Try importing the common Google AI python SDKs
try:
    import google.generativeai as genai
    HAS_LEGACY_SDK = True
except ImportError:
    HAS_LEGACY_SDK = False

try:
    from google import genai as new_genai
    HAS_NEW_SDK = True
except ImportError:
    HAS_NEW_SDK = False

def list_available_models():
    load_dotenv()
    api_key = os.getenv("GOOGLE_API_KEY")
    
    if not api_key:
        print("ERROR: GOOGLE_API_KEY is not set in your .env file.")
        return

    print(f"Testing API Key: {api_key[:10]}... (truncated)")
    
    if HAS_LEGACY_SDK:
        print("\n--- Listing Models using 'google.generativeai' ---")
        genai.configure(api_key=api_key)
        try:
            for m in genai.list_models():
                methods = ", ".join(m.supported_generation_methods)
                is_embed = "✅ EMBEDDING_MODEL" if "embedContent" in methods else ""
                print(f"Model: {m.name: <35} | {is_embed}")
        except Exception as e:
            print(f"Error listing models: {e}")
            
    if HAS_NEW_SDK:
        print("\n--- Listing Models using 'google-genai' ---")
        client = new_genai.Client(api_key=api_key)
        try:
            for m in client.models.list():
                methods = ", ".join(m.supported_actions) if hasattr(m, 'supported_actions') and m.supported_actions else "Unknown"
                is_embed = "✅ EMBEDDING_MODEL" if "embedContent" in methods else ""
                name = m.name if hasattr(m, 'name') else str(m)
                print(f"Model: {name: <35} | {is_embed}")
        except Exception as e:
            print(f"Error listing models: {e}")

if __name__ == "__main__":
    list_available_models()
