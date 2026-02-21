# Project Constitution: B.L.A.S.T

## Data Schemas

### 1. Raw Input Shape (User Configuration & Request)
```json
{
  "jira_config": {
    "base_url": "string",
    "email": "string",
    "api_token": "string"
  },
  "llm_config": {
    "provider": "enum(grok|ollama)",
    "api_key": "string (optional for Ollama)",
    "model": "string",
    "server_url": "string (default: http://localhost:11434)"
  },
  "jira_ticket_id": "string"
}
```

### 2. Jira Fetched Data Shape (Intermediate)
```json
{
  "ticket_id": "string",
  "summary": "string",
  "description": "string",
  "acceptance_criteria": "string",
  "priority": "string",
  "assignee": "string",
  "components": ["string"],
  "labels": ["string"],
  "linked_issues": ["string"],
  "attachments": ["string"]
}
```

### 3. LLM Output Shape (Test Plan Blueprint)
```json
{
  "test_plan": {
    "objective": "string",
    "scope": "string",
    "out_of_scope": "string",
    "assumptions": "string",
    "test_strategy": "string",
    "test_scenarios": [
      {
        "id": "string",
        "description": "string",
        "expected_result": "string"
      }
    ],
    "risk_analysis": "string",
    "environment": "string",
    "test_data": "string",
    "entry_exit_criteria": "string",
    "deliverables": "string"
  }
}
```

## Behavioral Rules
- **Local Isolation**: The system must run locally. API keys must never be exposed to the frontend (backend handles calls).
- **Template Obedience**: The selected LLM (Grok or Ollama) must receive structured JSON, return structured output, and follow the template hierarchy exactly.
- **Fail-Safe Integrity**: The system must smoothly handle swapping between Cloud LLM and Local LLM. Priority is reliability over speed. Do not guess at business logic.

## Architectural Invariants
- 3-Layer Architecture must be maintained:
  - **Layer 1**: SOPs in `architecture/`. Check logic changes here first.
  - **Layer 2**: Navigation (Decision routing layer).
  - **Layer 3**: Deterministic Tools in `tools/` (Python/Node.js scripts).
- **Data-First Rule**: Coding only begins once the payload shape is confirmed.
- **The Golden Rule**: If logic changes, update the SOP before updating the code.
