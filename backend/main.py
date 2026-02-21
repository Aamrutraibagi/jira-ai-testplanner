import os
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from dotenv import load_dotenv

import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.jira_fetcher import fetch_jira_ticket
from tools.llm_connector import generate_test_plan
from tools.pdf_generator import create_pdf

# Load environment variables
load_dotenv()

app = FastAPI(title="Jira Test Plan Generator API")

# Configure CORS for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict to frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------
# Request Models
# ---------------------------------------------------------

class JiraRequest(BaseModel):
    ticket_id: str
    jira_url: Optional[str] = None
    jira_email: Optional[str] = None
    jira_token: Optional[str] = None

class TestPlanRequest(BaseModel):
    jira_data: dict
    llm_provider: str = "ollama" # or "grok"
    model_name: str = "gpt-oss:120b-cloud"
    ollama_url: Optional[str] = None
    grok_key: Optional[str] = None

# ---------------------------------------------------------
# Routes (Layer 2: Navigation)
# ---------------------------------------------------------

@app.get("/")
def read_root():
    return {"status": "ok", "message": "Jira Test Plan API is running."}

@app.post("/api/jira/fetch")
def fetch_ticket(request: JiraRequest):
    """
    Layer 2 Route: Handle request to fetch Jira ticket details.
    Routes to Layer 3 tool: `jira_fetcher.py`
    """
    try:
        jira_data = fetch_jira_ticket(
            request.ticket_id, 
            request.jira_url, 
            request.jira_email, 
            request.jira_token
        )
        return {"status": "success", "data": jira_data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/testplan/generate")
def generate_plan(request: TestPlanRequest):
    """
    Layer 2 Route: Handle request to generate test plan via LLM.
    Routes to Layer 3 tool: `llm_connector.py`
    """
    try:
        # 1. Generate Structured Content via LLM
        plan_content = generate_test_plan(
            request.jira_data, 
            request.llm_provider, 
            request.model_name,
            request.ollama_url,
            request.grok_key
        )
        
        # 2. Generate PDF
        pdf_path = create_pdf(plan_content, request.jira_data.get("ticket_id", "Unknown"))
        
        return {
            "status": "success", 
            "message": "Test plan generated successfully",
            "pdf_url": f"/api/download?file={os.path.basename(pdf_path)}"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/download")
def download_pdf(file: str):
    """
    Layer 2 Route: Handle request to download the generated PDF.
    """
    tmp_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".tmp")
    file_path = os.path.join(tmp_dir, file)
    
    # Security check: ensure the file exists and is within the .tmp directory
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
        
    if not os.path.abspath(file_path).startswith(os.path.abspath(tmp_dir)):
        raise HTTPException(status_code=403, detail="Forbidden file access")
        
    return FileResponse(
        path=file_path, 
        filename=file, 
        media_type='application/pdf'
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
