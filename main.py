from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
import datetime
from fastapi.middleware.cors import CORSMiddleware
from typing import List

from database import engine, Base, get_db
import models
import schemas
import sla_scheduler  # scheduler starts automatically


app = FastAPI()
#####################################
from fastapi import HTTPException

@app.put("/complaints/{complaint_id}")
def update_complaint(complaint_id: int, status: str, resolution: str = "", db: Session = Depends(get_db)):
    complaint = db.get(models.Complaint, complaint_id)
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
    
    complaint.status = status
    if resolution:
        complaint.resolution_note = resolution  # optional field you can add in models
    db.commit()
    db.refresh(complaint)
    return complaint
###################################################################
# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create tables if not exist
Base.metadata.create_all(bind=engine)

# -------------------------------
# Helper functions
# -------------------------------
def get_department(category):
    mapping = {
        "Road": "Public Works",
        "Garbage": "Sanitation",
        "Water": "Water Supply",
        "Electricity": "Electric Board"
    }
    return mapping.get(category, "General Department")

def get_priority(category):
    priority_map = {
        "Road": 8,
        "Garbage": 7,
        "Water": 9,
        "Electricity": 9
    }
    return priority_map.get(category, 5)

def get_sla(priority):
    if priority >= 9:
        return datetime.timedelta(hours=12)
    elif priority >= 7:
        return datetime.timedelta(days=1)
    else:
        return datetime.timedelta(days=2)

# -------------------------------
# Routes
# -------------------------------
@app.get("/")
def home():
    return {"message": "API Running"}

@app.get("/test")
def test():
    return {"status": "working"}

@app.post("/complaints", response_model=schemas.ComplaintResponse)
def create_complaint(complaint: schemas.ComplaintCreate,
                     db: Session = Depends(get_db)):

    department = get_department(complaint.category)
    priority = get_priority(complaint.category)
    sla_time = get_sla(priority)

    new_complaint = models.Complaint(
        title=complaint.title,
        description=complaint.description,
        category=complaint.category,
        location=complaint.location,
        department=department,
        priority_score=priority,
        sla_deadline=datetime.datetime.utcnow() + sla_time
    )

    db.add(new_complaint)
    db.commit()
    db.refresh(new_complaint)

    return new_complaint

@app.get("/complaints")
def get_complaints(db: Session = Depends(get_db)):
    return db.query(models.Complaint).all()

# -------------------------------
# GET complaints by department
# -------------------------------
@app.get("/complaints/department/{dept}")
def get_complaints_by_department(dept: str, db: Session = Depends(get_db)):
    return db.query(models.Complaint).filter(models.Complaint.department == dept).all()

@app.get("/complaints", response_model=List[schemas.ComplaintResponse])
def get_complaints(db: Session = Depends(get_db)):
    return db.query(models.Complaint).all()


@app.put("/resolve/{complaint_id}")
def resolve_complaint(complaint_id: int, db: Session = Depends(get_db)):
    complaint = db.get(models.Complaint, complaint_id)
    if complaint:
        complaint.status = "Resolved"
        db.commit()
        return {"message": "Resolved"}
    return {"error": "Complaint not found"}
@app.get("/admin/complaints", response_model=List[schemas.ComplaintResponse])
def get_all_complaints(db: Session = Depends(get_db)):
    return db.query(models.Complaint).all()
