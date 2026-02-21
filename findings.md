# Phase 1: Blueprint Findings

## Discovery Questions Answered (Extracted from prompt.md)

1. **North Star:**
   Design and build a locally running web application that automatically generates a structured Test Plan document using Jira ticket details, a predefined Test Plan PDF template, and a user-selected LLM (Grok or Ollama).

2. **Integrations:**
   - **Jira API**: Needs Base URL, Email, and API Token to fetch issue data (`GET /rest/api/3/issue/{issueIdOrKey}`).
   - **Cloud LLM (Grok)**: Needs API Key and Model Selector.
   - **Local LLM (Ollama)**: Needs Server URL (default: http://localhost:11434) and Model Name.

3. **Source of Truth:**
   - Dynamic Data: Jira platform.
   - Structural Layout: Predefined template file `templates/test-plan.pdf`.

4. **Delivery Payload:**
   A final standalone Document (PDF primarily, DOCX as an optional enhancement) representing the generated Test Plan that the user can download.

5. **Behavioral Rules:**
   - Must be a locally run application.
   - External API keys must exist solely on the Backend (security boundary constraint).
   - Strict layout tracing from the PDF template.
   - Modular, scalable production-grade architecture.

## Constraints & Edge Cases to Consider
- Parsing complex PDF logic (Fallback: Convert PDF to structured JSON for mapping).
- Switching gracefully between Cloud and Local LLMs.
- Handling empty fields when fetching missing information from Jira (like attachments).
