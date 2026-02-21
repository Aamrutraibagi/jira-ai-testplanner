# PDF Formatting Architecture SOP
**Layer:** 1 (Architecture & Navigation)
**Component:** Document Generator

## Goal
Transform the structured JSON Test Plan returned by the LLM into a professionally formatted PDF (or DOCX) that can be downloaded by the user.

## Inputs required from Layer 2 (Backend)
- `test_plan_data`: Dictionary (from `llm_connector.py` output)
- `output_format`: String ('pdf' or 'docx', defaults to 'pdf')

## Tool Logic (Layer 3: `tools/pdf_generator.py`)
1. Receive `test_plan_data`.
2. Map fields to a predefined layout engine (e.g., using `ReportLab`, `FPDF`, or mapping HTML to PDF).
3. Generate standard headers (Title: "Test Plan - [Objective snippet]", Date, Version).
4. Iterate through `test_plan_data` sections (Objective, Scope, Scenarios, etc.).
   - Format test scenarios into clean tables.
   - Use bold headings that match the original `templates/test-plan.pdf`.
5. Save the generated document to a temporary file in `.tmp/`.
6. Return the absolute file path to the Backend.

## Edge Cases
- **Pagination breaks**: Long test scenarios may break weirdly across pages. Ensure tables don't split rows if possible.
- **Missing Data**: Sections from the LLM that are empty or null should be printed as "N/A" or "Not specified for this ticket."
- **File Cleanup**: Temporary PDFs in `.tmp/` should be cleared periodically or removed after being sent to the client.
