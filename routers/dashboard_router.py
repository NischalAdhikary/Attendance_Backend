from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from datetime import date

from db import get_db
from models import Attendance, Student, Section, Class

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)


@router.get("/summary")
async def get_dashboard_summary(db: Session = Depends(get_db)):
    """
    Returns:
      - total_classes   : number of distinct classes
      - total_students  : total students across all sections
      - sections_status : list of every section with whether attendance
                          was marked today (has at least one record)
    """
    today = date.today()

    total_classes = db.query(func.count(Class.id)).scalar()
    total_students = db.query(func.count(Student.id)).scalar()

    # All sections joined with their class name
    sections = (
        db.query(Section, Class)
        .join(Class, Section.class_id == Class.id)
        .all()
    )

    # For each section, check if any attendance record exists for today
    sections_status = []
    for section, cls in sections:
        count = (
            db.query(func.count(Attendance.id))
            .join(Student, Attendance.student_id == Student.id)
            .filter(
                Student.section_id == section.id,
                Attendance.date == today,
            )
            .scalar()
        )
        sections_status.append({
            "section_id":   section.id,
            "section_name": section.name,
            "class_id":     cls.id,
            "class_name":   cls.name,
            "marked":       count > 0,   # True = attendance taken today
            "record_count": count,
        })

    return {
        "status": "success",
        "data": {
            "total_classes":   total_classes,
            "total_students":  total_students,
            "today":           str(today),
            "sections_status": sections_status,
        },
    }