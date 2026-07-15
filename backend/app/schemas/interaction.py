from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class InteractionBase(BaseModel):
    hcp_id: int
    rep_name: Optional[str] = "Field Rep"
    interaction_type: Optional[str] = "Meeting"
    date: str
    time: Optional[str] = None
    attendees: Optional[str] = None
    topics_discussed: Optional[str] = None
    raw_notes: Optional[str] = None
    ai_summary: Optional[str] = None
    products_mentioned: Optional[str] = None
    samples_shared: Optional[str] = None
    samples_count: Optional[int] = 0
    sentiment: Optional[str] = "Neutral"
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None
    ai_suggestions: Optional[str] = None


class InteractionCreate(InteractionBase):
    pass


class InteractionUpdate(BaseModel):
    hcp_id: Optional[int] = None
    rep_name: Optional[str] = None
    interaction_type: Optional[str] = None
    date: Optional[str] = None
    time: Optional[str] = None
    attendees: Optional[str] = None
    topics_discussed: Optional[str] = None
    raw_notes: Optional[str] = None
    ai_summary: Optional[str] = None
    products_mentioned: Optional[str] = None
    samples_shared: Optional[str] = None
    samples_count: Optional[int] = None
    sentiment: Optional[str] = None
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None
    ai_suggestions: Optional[str] = None


class InteractionResponse(InteractionBase):
    id: int
    created_at: datetime
    updated_at: datetime
    hcp_name: Optional[str] = None

    model_config = {"from_attributes": True}


class ChatMessage(BaseModel):
    message: str
    session_id: Optional[str] = "default"


class ChatResponse(BaseModel):
    reply: str
    tool_used: Optional[str] = None
    data: Optional[dict] = None
    session_id: str
