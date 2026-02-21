import os
import requests
import json
from dotenv import load_dotenv
from typing import Optional

load_dotenv()

TEMPLATE_STRUCTURE = """
- Objective
- Scope
- Out of Scope
- Assumptions
- Test Strategy
- Test Scenarios
  - ID, Description, Expected Result
- Risk Analysis
- Environment
- Test Data
- Entry/Exit Criteria
- Deliverables
"""

def get_system_prompt() -> str:
    return """You are a Senior QA Architect. Your task is to generate a structured Test Plan document in purely valid JSON format. 
You MUST adhere exactly to the provided Template Structure and base all assertions exclusively on the provided Jira Data.
Do NOT invent details that contradict the Jira data. Do NOT include any markdown formatting or explanatory text outside the JSON object.

The output MUST be a single JSON object with a root key "test_plan", matching exactly this structure:
{
  "test_plan": {
    "objective": "string", "scope": "string", "out_of_scope": "string", "assumptions": "string",
    "test_strategy": "string", "risk_analysis": "string", "environment": "string",
    "test_data": "string", "entry_exit_criteria": "string", "deliverables": "string",
    "test_scenarios": [{"id": "string", "description": "string", "expected_result": "string"}]
  }
}
"""

def generate_test_plan(jira_data: dict, provider: str = "ollama", model_name: str = "gpt-oss:120b-cloud", ollama_url: Optional[str] = None, grok_key: Optional[str] = None) -> dict:
    """
    Layer 3 Tool: Sends Jira data to an LLM to generate a test plan based on a template.
    Conforms to architecture/llm_processing.md
    """
    user_prompt = f"Template Structure:\n{TEMPLATE_STRUCTURE}\n\nJira Data:\n{json.dumps(jira_data, indent=2)}"
    
    if provider.lower() == "ollama":
        return _call_ollama(user_prompt, model_name, ollama_url)
    elif provider.lower() == "grok":
        return _call_grok(user_prompt, model_name, grok_key)
    else:
        raise Exception(f"Unsupported LLM provider: {provider}")


def _call_ollama(user_prompt: str, model: str, custom_url: Optional[str] = None) -> dict:
    server_url = (custom_url or os.getenv("OLLAMA_SERVER_URL", "http://localhost:11434")).rstrip("/")
    url = f"{server_url}/api/chat"
    
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": get_system_prompt()},
            {"role": "user", "content": user_prompt}
        ],
        "format": "json", # Enforce JSON return from mapping
        "stream": False
    }
    
    response = requests.post(url, json=payload, timeout=120)
    if response.status_code != 200:
        raise Exception(f"Ollama Error ({response.status_code}): {response.text}")
        
    try:
        content = response.json().get("message", {}).get("content", "{}")
        return json.loads(content)
    except json.JSONDecodeError:
        raise Exception("Ollama did not return valid JSON.")

def _call_grok(user_prompt: str, model: str = "openai/gpt-oss-120b", custom_key: Optional[str] = None) -> dict:
    api_key = custom_key or os.getenv("GROK_API_KEY")
    if not api_key: raise Exception("GROK_API_KEY is not set.")
    
    url = "https://api.x.ai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": get_system_prompt()},
            {"role": "user", "content": user_prompt}
        ]
    }
    
    response = requests.post(url, headers=headers, json=payload, timeout=120)
    if response.status_code != 200:
        raise Exception(f"Grok Error ({response.status_code}): {response.text}")
        
    try:
        content = response.json()["choices"][0]["message"]["content"]
        # Scrub codeblock markers if present
        if content.startswith("```json"): content = content[7:]
        if content.endswith("```"): content = content[:-3]
        return json.loads(content.strip())
    except Exception as e:
        raise Exception(f"Failed to parse Grok output as JSON: {str(e)}")
