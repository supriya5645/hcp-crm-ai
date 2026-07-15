from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class HCPBase(BaseModel):
    name: str
    specialty: Optional[str] = None
    territory: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    npi_number: Optional[str] = None
    institution: Optional[str] = None
    prescribing_behavior: Optional[str] = "Moderate"


class HCPCreate(HCPBase):
    pass


class HCPUpdate(BaseModel):
    name: Optional[str] = None
    specialty: Optional[str] = None
    territory: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    institution: Optional[str] = None
    prescribing_behavior: Optional[str] = None


class HCPResponse(HCPBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
