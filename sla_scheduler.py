from apscheduler.schedulers.background import BackgroundScheduler
from database import SessionLocal
from models import Complaint
import datetime

def check_sla_and_escalate():
    db = SessionLocal()
    now = datetime.datetime.utcnow()
    complaints = db.query(Complaint).filter(
        Complaint.sla_deadline < now,
        Complaint.status != "Resolved",
        Complaint.escalated == False
    ).all()

    for c in complaints:
        c.escalated = True
        c.status = "Escalated"

    db.commit()
    db.close()

scheduler = BackgroundScheduler()
scheduler.add_job(check_sla_and_escalate, "interval", minutes=1)
scheduler.start()
