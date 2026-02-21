import os
import requests
from dotenv import load_dotenv
from requests.auth import HTTPBasicAuth

# Load environment variables
load_dotenv()

def test_jira_connection():
    # 1. Gather credentials
    base_url = os.getenv("JIRA_BASE_URL", "").rstrip("/")
    email = os.getenv("JIRA_EMAIL")
    api_token = os.getenv("JIRA_API_TOKEN")

    if not all([base_url, email, api_token]):
        print("❌ Error: Missing Jira credentials in .env file.")
        print("Please ensure JIRA_BASE_URL, JIRA_EMAIL, and JIRA_API_TOKEN are set.")
        return False

    print(f"🔄 Attempting to connect to Jira at: {base_url}")
    
    # We will test connection by fetching the current user profile
    # Endpoint: /rest/api/3/myself
    url = f"{base_url}/rest/api/3/myself"
    
    auth = HTTPBasicAuth(email, api_token)
    headers = {
        "Accept": "application/json"
    }

    try:
        response = requests.get(url, headers=headers, auth=auth, timeout=10)
        
        if response.status_code == 200:
            user_data = response.json()
            print("✅ Handshake Successful!")
            print(f"👤 Authenticated as: {user_data.get('displayName', 'Unknown User')} ({user_data.get('emailAddress', 'Unknown Email')})")
            return True
        elif response.status_code == 401:
            print(f"❌ Handshake Failed (401 Unauthorized): API token or email is incorrect.")
        elif response.status_code == 403:
             print(f"❌ Handshake Failed (403 Forbidden): Token does not have sufficient permissions.")
        else:
             print(f"❌ Handshake Failed ({response.status_code}): {response.text}")
             
    except requests.exceptions.RequestException as e:
        print(f"❌ Connection Error: {str(e)}")
        
    return False

if __name__ == "__main__":
    print("=== Jira API Handshake Link Test ===")
    test_jira_connection()
