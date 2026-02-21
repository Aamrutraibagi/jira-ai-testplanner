# AI Test Plan Generator (BLAST Protocol)

## Overview
This is a locally running AI QA Architect application that fetches Jira ticket details, pairs them with a predefined Test Plan PDF template, and commands a Large Language Model (local Ollama or cloud Grok) to generate a fully formatted Test Plan document.

![AI Agent Screenshot](./screenshot.png)

Built adhering to the **B.L.A.S.T.** (Blueprint, Link, Architect, Stylize, Trigger) protocol and a strict 3-Layer deterministic architecture.

---

## Folder Structure
- `/architecture` - Layer 1: SOPs controlling the application logic.
- `/backend` - Layer 2: FastAPI routing and decision logic.
- `/tools` - Layer 3: Deterministic Python engines (Jira fetcher, LLM connector, PDF generator).
- `/frontend` - Phase 4: Clean Vanilla HTML/JS UI.
- `/.tmp` - Temporary file storage for generated PDFs.

---

## 🚀 Setup & Installation

### Prerequisites
1. **Python 3.9+** installed locally.
2. **Ollama** installed locally (if you plan to use local models).
   - [Download Ollama here](https://ollama.com/)
   - Optional: Run `ollama run llama3` in your terminal to download your first model.

### 1. Backend Setup
1. Open a terminal in the root folder (`JiraIntegration_Project_LLM`).
2. Install the required Python dependencies:
   ```bash
   pip install fastapi uvicorn pydantic requests python-dotenv reportlab
   ```
3. Open the `.env` file in the root directory and add your credentials:
   ```env
   JIRA_BASE_URL=https://your-domain.atlassian.net
   JIRA_EMAIL=your-email@example.com
   JIRA_API_TOKEN=your-jira-api-token
   GROK_API_KEY=your-grok-api-key
   OLLAMA_SERVER_URL=http://localhost:11434
   ```

### 2. Start the Backend Server
```bash
python -m uvicorn backend.main:app --reload
```
*The server will start at `http://127.0.0.1:8000`*

### 3. Start the Frontend
Simply open `frontend/index.html` in your web browser. 
*(Alternatively, use a lightweight server like `python -m http.server 8080` inside the `frontend` folder and navigate to `http://localhost:8080`)*

---

## Usage Workflow
1. Open the UI in your browser.
2. Enter a valid Jira Ticket ID (e.g., `VWO-Z1`) and click **Fetch**.
3. Select your LLM Provider (Ollama or Grok) and input the model name.
4. Click **Generate Test Plan PDF**.
5. Download the final Test Plan document when it appears!
