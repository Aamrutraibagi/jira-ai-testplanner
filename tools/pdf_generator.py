import os
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from datetime import datetime

def create_pdf(plan_dict: dict, ticket_id: str) -> str:
    """
    Layer 3 Tool: Generates PDF from structured JSON payload.
    Conforms to architecture/pdf_generation.md
    """
    tmp_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".tmp")
    os.makedirs(tmp_dir, exist_ok=True)
    
    file_name = f"TestPlan_{ticket_id}_{datetime.now().strftime('%Y%m%d%H%M')}.pdf"
    file_path = os.path.join(tmp_dir, file_name)
    
    doc = SimpleDocTemplate(file_path, pagesize=letter, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = styles['Heading1']
    title_style.alignment = 1 # Center
    h2_style = styles['Heading2']
    h2_style.textColor = colors.HexColor("#0052CC") # Jira Blue
    normal_style = styles['Normal']
    normal_style.wordWrap = 'CJK'
    
    story = []
    
    plan_data = plan_dict.get("test_plan", plan_dict) if isinstance(plan_dict, dict) else {}
    objective = plan_data.get("objective", "Generated Test Plan")
    
    # Header
    story.append(Paragraph(f"Test Plan: {ticket_id}", title_style))
    story.append(Spacer(1, 12))
    story.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles['Italic']))
    story.append(Spacer(1, 24))
    
    # Iterate Sections
    sections = [
        ("Objective", "objective"),
        ("Scope", "scope"),
        ("Out of Scope", "out_of_scope"),
        ("Assumptions", "assumptions"),
        ("Test Strategy", "test_strategy"),
        ("Risk Analysis", "risk_analysis"),
        ("Environment", "environment"),
        ("Test Data", "test_data"),
        ("Entry / Exit Criteria", "entry_exit_criteria"),
        ("Deliverables", "deliverables")
    ]
    
    for title, key in sections:
        content = plan_data.get(key, "N/A")
        if content:
            story.append(Paragraph(title, h2_style))
            story.append(Spacer(1, 6))
            story.append(Paragraph(str(content).replace('\n', '<br/>'), normal_style))
            story.append(Spacer(1, 12))
            
    # Test Scenarios Table
    scenarios = plan_data.get("test_scenarios", [])
    if scenarios:
        story.append(Paragraph("Test Scenarios", h2_style))
        story.append(Spacer(1, 6))
        
        table_data = [["ID", "Description", "Expected Result"]]
        for s in scenarios:
            table_data.append([
                Paragraph(str(s.get("id", "")), normal_style),
                Paragraph(str(s.get("description", "")), normal_style),
                Paragraph(str(s.get("expected_result", "")), normal_style)
            ])
            
        t = Table(table_data, colWidths=[50, 250, 250])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#F4F5F7")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor("#DFE1E6"))
        ]))
        story.append(t)
        
    doc.build(story)
    return file_path
