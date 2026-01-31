"""
FastAPI endpoints for Pharmacy Safety Agent
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import os
import sys

# Add parent directory to path
_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _BASE_DIR not in sys.path:
    sys.path.insert(0, _BASE_DIR)

from agent.pharmacy_agent import PharmacySafetyAgent

app = FastAPI(
    title="Pharmacy Safety & ADR Risk Assessment API",
    description="AI agent for evaluating drug safety, side effects, and risk assessment",
    version="1.0.0"
)

# Initialize agent (lazy loading)
_agent: Optional[PharmacySafetyAgent] = None

def get_agent() -> PharmacySafetyAgent:
    """Get or create the pharmacy safety agent"""
    global _agent
    if _agent is None:
        api_key = os.getenv("OPENAI_API_KEY")
        # Allow running without API key (rule-based only, no LLM)
        if not api_key:
            api_key = None  # Agent will work in rule-based mode
        _agent = PharmacySafetyAgent(openai_api_key=api_key)
    return _agent

class DrugAssessmentRequest(BaseModel):
    """Request model for drug assessment"""
    drug_name: str

class DrugAssessmentResponse(BaseModel):
    """Response model for drug assessment"""
    drug_name: str
    generic_name: Optional[str] = None
    found: bool
    risk_level: Optional[str] = None
    risk_emoji: Optional[str] = None
    risk_score: Optional[int] = None
    risk_factors: Optional[list] = None
    pregnancy_category: Optional[str] = None
    csa: Optional[str] = None
    alcohol_interaction: Optional[str] = None
    adr_severity: Optional[str] = None
    explanation: Optional[str] = None
    advice: Optional[str] = None
    disclaimer: Optional[str] = None
    error: Optional[str] = None

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Pharmacy Safety & ADR Risk Assessment API",
        "version": "1.0.0",
        "endpoints": {
            "assess": "/assess",
            "health": "/health"
        }
    }

@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy"}

@app.post("/assess", response_model=DrugAssessmentResponse)
async def assess_drug_safety(request: DrugAssessmentRequest):
    """
    Assess drug safety and return risk assessment
    
    Args:
        request: DrugAssessmentRequest with drug_name
        
    Returns:
        DrugAssessmentResponse with complete safety assessment
    """
    try:
        agent = get_agent()
        result = agent.assess_drug_safety(request.drug_name)
        return DrugAssessmentResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error assessing drug: {str(e)}")

@app.get("/assess/{drug_name}", response_model=DrugAssessmentResponse)
async def assess_drug_safety_get(drug_name: str):
    """GET endpoint for drug assessment"""
    request = DrugAssessmentRequest(drug_name=drug_name)
    return await assess_drug_safety(request)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
