import os
import requests
from requests.auth import HTTPBasicAuth
import json
from dotenv import load_dotenv
from typing import Optional

load_dotenv()

def fetch_jira_ticket(ticket_id: str, ui_url: Optional[str] = None, ui_email: Optional[str] = None, ui_token: Optional[str] = None) -> dict:
    """
    Layer 3 Tool: Deterministic script to fetch Jira issue data.
    Conforms to rules in architecture/jira_integration.md
    """
    base_url = (ui_url or os.getenv("JIRA_BASE_URL", "")).rstrip("/")
    email = ui_email or os.getenv("JIRA_EMAIL")
    api_token = ui_token or os.getenv("JIRA_API_TOKEN")

    if not all([base_url, email, api_token]):
        raise Exception("Missing Jira credentials in environment variables.")

    url = f"{base_url}/rest/api/3/issue/{ticket_id}"
    auth = HTTPBasicAuth(email, api_token)
    headers = {"Accept": "application/json"}

    response = requests.get(url, headers=headers, auth=auth, timeout=10)

    if response.status_code == 404:
        raise Exception(f"Ticket {ticket_id} not found.")
    elif response.status_code in [401, 403]:
        raise Exception("Authentication failed or insufficient permissions.")
    elif response.status_code != 200:
        raise Exception(f"Jira API error ({response.status_code}): {response.text}")

    data = response.json()
    fields = data.get("fields", {})

    # Extract plain text from Atlassian Document Format (ADF)
    def extract_text_from_adf(adf_content):
        if not isinstance(adf_content, dict): return str(adf_content) if adf_content else ""
        text_content = []
        if 'content' in adf_content:
            for block in adf_content['content']:
                if 'content' in block:
                    for text_node in block['content']:
                        if 'text' in text_node:
                            text_content.append(text_node['text'])
        return " ".join(text_content).strip()

    # Map to schema defined in gemini.md
    mapped_data = {
        "ticket_id": data.get("key", ticket_id),
        "summary": fields.get("summary", ""),
        "description": extract_text_from_adf(fields.get("description", {})),
        "acceptance_criteria": "", # Might require custom field mapping in production
        "priority": fields.get("priority", {}).get("name", "Unspecified"),
        "assignee": fields.get("assignee", {}).get("displayName", "Unassigned") if fields.get("assignee") else "Unassigned",
        "components": [c.get("name") for c in fields.get("components", [])],
        "labels": fields.get("labels", []),
        "linked_issues": [link.get("outwardIssue", {}).get("key") or link.get("inwardIssue", {}).get("key") for link in fields.get("issuelinks", [])],
        "attachments": [att.get("filename") for att in fields.get("attachment", [])]
    }

    return mapped_data

if __name__ == "__main__":
    # Test execution
    print(json.dumps(fetch_jira_ticket("VWO-Z1"), indent=2))
