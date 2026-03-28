from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert
from typing import List
from datetime import date
from pydantic import BaseModel
from sqlalchemy import func

from db import get_db
from models import Attendance, Student

router = APIRouter(
    prefix="/attendance",
    tags=["Attendance"]
)


class AttendanceCreate(BaseModel):
    student_id: int
    status: str  # 'P', 'A', 'L'
    date: date
    note: str = ""


class AttendanceUpdate(BaseModel):
    status: str
    note: str = ""



@router.post("/bulk")
async def bulk_upsert_attendance(
    data: List[AttendanceCreate],
    db: Session = Depends(get_db)
):
    if not data:
        raise HTTPException(
            status_code=400,
            detail="Attendance list cannot be empty"
        )

    first_entry = data[0]

    already_exists = db.query(Attendance).filter(
        Attendance.student_id == first_entry.student_id,
        Attendance.date == first_entry.date
    ).first()

    if already_exists:
        raise HTTPException(
            status_code=400,
            detail="Attendance has already been marked for this date."
        )

    try:
        for entry in data:
            stmt = insert(Attendance).values(
                student_id=entry.student_id,
                date=entry.date,
                status=entry.status,
                note=entry.note
            )

            stmt = stmt.on_conflict_do_update(
                index_elements=["student_id", "date"],
                set_={
                    "status": stmt.excluded.status,
                    "note": stmt.excluded.note,
                    "created_at": func.now()
                }
            )

            db.execute(stmt)

        db.commit()
        return {
            "status": "success",
            "message": "Attendance saved."
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Database error: {str(e)}"
        )


@router.put("/{attendance_id}")
async def update_attendance(
    attendance_id: int,
    payload: AttendanceUpdate,
    db: Session = Depends(get_db),
):
    """
    Edit the status and/or note of one attendance record by its primary key ID.
    Called from the View Attendance page when the user clicks edit on a row.
    """
    record = db.query(Attendance).filter(Attendance.id == attendance_id).first()

    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Attendance record {attendance_id} not found",
        )

    if payload.status not in ("P", "A", "L"):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="status must be one of: P, A, L",
        )

    try:
        record.status = payload.status
        record.note = payload.note
        db.commit()
        db.refresh(record)

        return {
            "status": "success",
            "message": "Attendance record updated.",
            "data": {
                "id": record.id,
                "student_id": record.student_id,
                "status": record.status,
                "note": record.note,
                "date": str(record.date),
            },
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Database error: {str(e)}"
        )


@router.delete("/{attendance_id}")
async def delete_attendance(
    attendance_id: int,
    db: Session = Depends(get_db),
):
    """
    Delete one attendance record by its primary key ID.
    Called from the View Attendance page when the user clicks delete on a row.
    """
    record = db.query(Attendance).filter(Attendance.id == attendance_id).first()

    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Attendance record {attendance_id} not found",
        )

    try:
        db.delete(record)
        db.commit()
        return {
            "status": "success",
            "message": "Attendance record deleted."
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Database error: {str(e)}"
        )


@router.get("/{section_id}/{attendance_date}")
async def get_section_attendance(
    section_id: int,
    attendance_date: date,
    db: Session = Depends(get_db)
):
    try:
        records = (
            db.query(Attendance, Student)
            .join(Student, Attendance.student_id == Student.id)
            .filter(
                Student.section_id == section_id,
                Attendance.date == attendance_date
            )
            .all()
        )

        data = []
        for attendance, student in records:
            data.append({
                "attendance_id": attendance.id,
                "student_id": student.id,
                "full_name": student.full_name,
                "roll_no": student.roll_no,
                "status": attendance.status,
                "note": attendance.note,
                "date": str(attendance.date),
            })

        return {
            "status": "success",
            "data": data,
            "message": f"Found {len(data)} records for date {attendance_date}"
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching attendance: {str(e)}"
        )