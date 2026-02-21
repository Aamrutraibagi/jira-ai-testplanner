# Jira Integration Architecture SOP
**Layer:** 1 (Architecture & Navigation)
**Component:** Jira API Fetcher

## Goal
To fetch raw issue details from Jira securely using a provided ticket ID (e.g., VWO-Z1) and credentials, and map it into the defined intermediate JSON structure.

## Inputs required from Layer 2 (Backend)
- `jira_ticket_id`: String
- `credentials`: Dictionary (`base_url`, `email`, `api_token`)

## Tool Logic (Layer 3: `tools/jira_fetcher.py`)
1. Receive input payload.
2. Build URL: `GET {base_url}/rest/api/3/issue/{jira_ticket_id}`.
3. Authenticate using HTTP Basic Auth (email + token).
4. Extract only essential fields explicitly:
   - Summary, Description, Acceptance Criteria (from custom fields if applicable), Priority, Assignee.
   - Components (array), Labels (array), Linked Issues (array), Attachments (array of URLs or names).
5. Error Handling:
   - If 404: Return "Ticket not found."
   - If 401/403: Return "Authentication failed. Check API keys and permissions."
   - If timeout: "Jira API timeout."

## Data Mapped Output Format (Must conform to `gemini.md`)
```json
{
  "ticket_id": "VWO-Z1",
  "summary": "...",
  "description": "...",
  "acceptance_criteria": "...",
  "priority": "...",
  "assignee": "...",
  "components": [],
  "labels": [],
  "linked_issues": [],
  "attachments": []
}
```

## Edge Cases
- Missing Fields: If a field like "acceptance_criteria" is empty or not tracked as a standard field, return an empty string or null gracefully rather than breaking.
- Rich Text Formatting: Jira returns Atlassian Document Format (ADF) for descriptions in API v3. The tool must parse ADF into plain text or markdown to pass to the LLM.
