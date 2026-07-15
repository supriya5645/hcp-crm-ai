from typing import TypedDict, Annotated, List, Optional
from langchain_core.messages import BaseMessage
import operator


class AgentState(TypedDict):
    """State schema for the CRM LangGraph agent."""
    messages: Annotated[List[BaseMessage], operator.add]
    session_id: str
    last_tool_used: Optional[str]
    last_tool_result: Optional[dict]
    hcp_id: Optional[int]
    interaction_id: Optional[int]
