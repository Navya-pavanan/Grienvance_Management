from pydantic import BaseModel
import datetime

class ComplaintCreate(BaseModel):
    title: str
    description: str
    category: str
    location: str

class ComplaintResponse(BaseModel):
    id: int
    title: str
    description: str
    category: str
    location: str
    department: str
    priority_score: int
    status: str
    sla_deadline: datetime.datetime
    escalated: bool

    class Config:
        from_attributes = True
