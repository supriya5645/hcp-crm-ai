from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.agents.crm_agent import CRMAgent
from app.schemas.interaction import ChatMessage, ChatResponse

router = APIRouter(prefix="/api/agent", tags=["AI Agent"])


@router.post("/chat", response_model=ChatResponse)
async def chat_with_agent(message: ChatMessage, db: AsyncSession = Depends(get_db)):
    """Send a message to the LangGraph CRM Agent."""
    agent = CRMAgent(db_session=db)
    result = await agent.chat(message.message, session_id=message.session_id)
    return ChatResponse(**result)


@router.get("/tools")
async def list_tools():
    """List all available LangGraph agent tools."""
    return {
        "tools": [
            {"name": "log_interaction", "description": "Log a new HCP interaction with AI summarization and entity extraction", "model": "gemma2-9b-it"},
            {"name": "edit_interaction", "description": "Modify an existing interaction using natural language edit instructions", "model": "gemma2-9b-it"},
            {"name": "search_hcp_profile", "description": "Search for HCPs by name, specialty, territory, or institution", "model": "N/A (DB query)"},
            {"name": "get_interaction_history", "description": "Retrieve full interaction history for an HCP with AI trend analysis", "model": "llama-3.3-70b-versatile"},
            {"name": "suggest_next_action", "description": "Generate next-best-action recommendations for an HCP", "model": "gemma2-9b-it"},
        ]
    }
