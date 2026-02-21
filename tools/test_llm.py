import os
import requests
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_ollama_connection():
    print("\n--- Testing Ollama (Local LLM) Connection ---")
    
    server_url = os.getenv("OLLAMA_SERVER_URL", "http://localhost:11434").rstrip("/")
    url = f"{server_url}/api/tags"
    
    print(f"🔄 Attempting to connect to Ollama at: {server_url}")
    
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            models = [model.get("name") for model in data.get("models", [])]
            print("✅ Ollama Handshake Successful!")
            print(f"📦 Available Local Models: {', '.join(models) if models else 'None installed'}")
            return True
        else:
             print(f"❌ Ollama Handshake Failed ({response.status_code}): {response.text}")
    except requests.exceptions.ConnectionError:
        print(f"❌ Ollama Connection Error: Cannot reach {server_url}.")
        print("💡 Ensure Ollama application is running locally.")
    except Exception as e:
         print(f"❌ Unexpected Error: {str(e)}")
         
    return False


def test_grok_connection():
    print("\n--- Testing Grok (Cloud LLM) Connection ---")
    
    api_key = os.getenv("GROK_API_KEY")
    if not api_key:
         print("⚠️ GROK_API_KEY not found in .env. Skipping Grok test.")
         print("To test Grok, add your API key to the .env file.")
         return False
         
    url = "https://api.x.ai/v1/models"
    
    print(f"🔄 Attempting to connect to xAI (Grok) API")
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            print("✅ Grok Handshake Successful!")
            return True
        elif response.status_code == 401:
            print(f"❌ Grok Handshake Failed (401 Unauthorized): Invalid API Key.")
        else:
             print(f"❌ Grok Handshake Failed ({response.status_code}): {response.text}")
    except Exception as e:
         print(f"❌ Unexpected Error during Grok handshake: {str(e)}")

    return False

if __name__ == "__main__":
    print("=== LLM Provider Handshake Link Test ===")
    test_ollama_connection()
    test_grok_connection()
