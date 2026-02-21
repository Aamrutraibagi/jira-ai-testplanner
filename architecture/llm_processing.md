# LLM Processing Architecture SOP
**Layer:** 1 (Architecture & Navigation)
**Component:** Unified LLM Interface (Ollama / Grok)

## Goal
Take the structured Jira JSON payload and system prompt, send it to the selected LLM provider, and ensure the LLM strictly returns a JSON object mapped to the PDF template layout.

## Inputs required from Layer 2 (Backend)
- `llm_config`: Dictionary (`provider`, `api_key`, `model`, `server_url`)
- `jira_data`: Dictionary (from `jira_fetcher.py`)
- `template_structure`: String (Sections extracted from the PDF template)

## Tool Logic (Layer 3: `tools/llm_connector.py`)
1. **Prompt Construction**:
   Combine the role constraint, Jira JSON data, and Template structure. Provide strict instructions to output nothing but pure JSON.
2. **Routing (Ollama vs. Grok)**:
   - **If Ollama (Local)**:
     - Endpoints: `{server_url}/api/chat` or `{server_url}/api/generate`.
     - Request format: Use `format: "json"` to enforce structured output if supported by model.
   - **If Grok (Cloud)**:
     - Endpoint: `https://api.x.ai/v1/chat/completions`.
     - Request Format: OpenAI compatible format (`messages` array). Add system prompt demanding JSON.
3. **Parsing**:
   Safely parse the raw string response block into a Python dictionary. Remove backticks (```json and ```) before parsing.

## Output Structure (Must conform to `gemini.md`)
```json
{
  "test_plan": {
    "objective": "...",
    "scope": "...",
    "out_of_scope": "...",
    "assumptions": "...",
    "test_strategy": "...",
    "test_scenarios": [{"id": "...", "description": "...", "expected_result": "..."}],
    "risk_analysis": "...",
    "environment": "...",
    "test_data": "...",
    "entry_exit_criteria": "...",
    "deliverables": "..."
  }
}
```

## Edge Cases
- **Hallucinations**: The LLM might invent details not in the Jira ticket. Prompt must emphasize strict inference based *only* on the provided Jira data.
- **Malformed JSON**: The script must attempt basic JSON cleanup (stripping codeblock syntax) and raise a specific `LLMFormatError` if parsing fails so the system can retry.
