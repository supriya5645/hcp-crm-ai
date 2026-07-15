from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    hcp_id = Column(Integer, ForeignKey("hcps.id"), nullable=False)
    rep_name = Column(String(255), nullable=True, default="Field Rep")
    interaction_type = Column(String(50), nullable=False, default="Meeting")
    date = Column(String(20), nullable=False)
    time = Column(String(10), nullable=True)
    attendees = Column(Text, nullable=True)
    topics_discussed = Column(Text, nullable=True)
    raw_notes = Column(Text, nullable=True)
    ai_summary = Column(Text, nullable=True)
    products_mentioned = Column(Text, nullable=True)
    samples_shared = Column(String(255), nullable=True)
    samples_count = Column(Integer, nullable=True, default=0)
    sentiment = Column(String(20), nullable=True, default="Neutral")
    outcomes = Column(Text, nullable=True)
    follow_up_actions = Column(Text, nullable=True)
    ai_suggestions = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    hcp = relationship("HCP", back_populates="interactions")
