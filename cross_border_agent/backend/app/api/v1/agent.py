# app/api/v1/agent.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from app.agents.orchestrator import AgentOrchestrator

router = APIRouter(prefix="/agent", tags=["AI Agent"])

class AgentChatRequest(BaseModel):
    message: str = Field(..., min_length=5, max_length=2000)
    context: Optional[Dict[str, Any]] = None
    session_id: Optional[str] = None

class FullAnalysisRequest(BaseModel):
    keyword: str = Field(..., min_length=2, max_length=200)
    marketplace: str = "US"

# Global agent instance (in production, use per-session instances)
_agent: Optional[AgentOrchestrator] = None

def get_agent() -> AgentOrchestrator:
    global _agent
    if _agent is None:
        _agent = AgentOrchestrator()
    return _agent

@router.post("/chat", summary="Chat with the AI agent")
async def chat_with_agent(req: AgentChatRequest):
    """
    Send a natural language message to the AI agent.
    The agent will use available tools to fulfill the request.

    Examples:
    - "Analyze the market for wireless earbuds"
    - "Calculate profit for a product selling at $29.99, cost $8, shipping $2"
    - "Generate an English listing for USB-C hub"
    """
    agent = get_agent()
    if req.session_id:
        pass  # In production: load session-specific agent
    response = await agent.run(req.message, req.context)
    return {"success": True, "data": {"response": response}}

@router.post("/full-analysis", summary="Run complete product analysis")
async def run_full_analysis(req: FullAnalysisRequest):
    """
    Run a comprehensive analysis pipeline for a product keyword:
    1. Market & competitor analysis
    2. SEO keyword research
    3. Profit estimation
    4. Trend analysis
    """
    agent = get_agent()
    result = await agent.run_full_product_analysis(req.keyword, req.marketplace)
    return {"success": True, "data": result}

@router.get("/capabilities", summary="List agent capabilities")
async def get_capabilities():
    """List all capabilities of the AI agent."""
    agent = get_agent()
    return {
        "success": True,
        "data": {
            "agent_name": agent.name,
            "capabilities": agent.get_capabilities(),
            "available_tools": [t["function"]["name"] for t in agent.tools],
        },
    }

@router.delete("/memory", summary="Clear agent conversation memory")
async def clear_memory():
    """Clear the agent's conversation memory to start fresh."""
    agent = get_agent()
    agent.clear_memory()
    return {"success": True, "message": "Agent memory cleared"}
