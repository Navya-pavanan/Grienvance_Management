from sqlalchemy import Column, Integer, String, DateTime, Boolean
from database import Base
import datetime

class Complaint(Base):
    __tablename__ = "complaints"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(String, nullable=False)
    category = Column(String, nullable=False)
    location = Column(String, nullable=False)
    department = Column(String)
    priority_score = Column(Integer)
    status = Column(String, default="Pending")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    sla_deadline = Column(DateTime)
    escalated = Column(Boolean, default=False)
    resolution_note = Column(String, nullable=True)
    