from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from db import get_db
from sqlalchemy import func
from models import Student, Section, Class, Attendance
from schemas import StudentCreate, StudentUpdate, MessageResponse

router = APIRouter(prefix="/students", tags=["Students"])

@router.get("/section/{section_id}", response_model=MessageResponse)
def get_students_by_section(section_id: int, db: Session = Depends(get_db)):
    try:
        records = (
            db.query(Student, Section, Class)
            .join(Section, Student.section_id == Section.id)
            .join(Class, Section.class_id == Class.id)
            .filter(Student.section_id == section_id)
            .order_by(Student.roll_no)
            .all()
        )

        data = [
            {
                "id": student.id,
                "full_name": student.full_name,
                "roll_no": student.roll_no,
                "section_id": section.id,
                "section_name": section.name,
                "class_id": class_obj.id,
                "class_name": class_obj.name,
                "created_at": student.created_at.isoformat() if student.created_at else None,
            }
            for student, section, class_obj in records
        ]

        return {
            "success": True,
            "message": "Students fetched successfully" if data else "No students found",
            "data": data
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Something went wrong while fetching students"
        )


@router.get("/", response_model=MessageResponse)
def get_students(db: Session = Depends(get_db)):
    try:
        records = (
            db.query(Student, Section, Class)
            .join(Section, Student.section_id == Section.id)
            .join(Class, Section.class_id == Class.id)
            .order_by(Class.name, Section.name, Student.roll_no)
            .all()
        )

        data = [
            {
                "id": student.id,
                "full_name": student.full_name,
                "roll_no": student.roll_no,
                "section_id": section.id,
                "section_name": section.name,
                "class_id": class_obj.id,
                "class_name": class_obj.name,
                "created_at": student.created_at.isoformat() if student.created_at else None,
            }
            for student, section, class_obj in records
        ]

        return {
            "success": True,
            "message": "Students fetched successfully" if data else "No students found",
            "data": data
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Something went wrong while fetching students"
        )


@router.post("/", response_model=MessageResponse)
def create_student(payload: StudentCreate, db: Session = Depends(get_db)):
    full_name = payload.full_name.strip().title()
    roll_no = payload.roll_no
    section_id = payload.section_id

    if not full_name:
        raise HTTPException(status_code=400, detail="Full name is required")

    try:
        section_obj = db.query(Section).filter(Section.id == section_id).first()

        if not section_obj:
            raise HTTPException(status_code=404, detail="Section not found")

        duplicate_roll = (
            db.query(Student)
            .filter(
                Student.section_id == section_id,
                Student.roll_no == roll_no
            )
            .first()
        )

        if duplicate_roll:
            raise HTTPException(
                status_code=400,
                detail="Roll number already exists in this section"
            )

        new_student = Student(
            section_id=section_id,
            full_name=full_name,
            roll_no=roll_no
        )

        db.add(new_student)
        db.commit()
        db.refresh(new_student)

        return {
            "success": True,
            "message": "Student created successfully",
            "data": {
                "id": new_student.id,
                "full_name": new_student.full_name,
                "roll_no": new_student.roll_no,
                "section_id": new_student.section_id
            }
        }

    except HTTPException:
        raise

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Database integrity error while creating student"
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Something went wrong while creating student"
        )


@router.put("/{student_id}", response_model=MessageResponse)
def update_student(
    student_id: int,
    payload: StudentUpdate,
    db: Session = Depends(get_db)
):
    full_name = payload.full_name.strip().title()
    roll_no = payload.roll_no
    section_id = payload.section_id

    if not full_name:
        raise HTTPException(status_code=400, detail="Full name is required")

    try:
        student_obj = db.query(Student).filter(Student.id == student_id).first()

        if not student_obj:
            raise HTTPException(status_code=404, detail="Student not found")

        section_obj = db.query(Section).filter(Section.id == section_id).first()

        if not section_obj:
            raise HTTPException(status_code=404, detail="Section not found")

        duplicate_roll = (
            db.query(Student)
            .filter(
                Student.section_id == section_id,
                Student.roll_no == roll_no,
                Student.id != student_id
            )
            .first()
        )

        if duplicate_roll:
            raise HTTPException(
                status_code=400,
                detail="Roll number already exists in this section"
            )

        student_obj.full_name = full_name
        student_obj.roll_no = roll_no
        student_obj.section_id = section_id

        db.commit()
        db.refresh(student_obj)

        return {
            "success": True,
            "message": "Student updated successfully",
            "data": {
                "id": student_obj.id,
                "full_name": student_obj.full_name,
                "roll_no": student_obj.roll_no,
                "section_id": student_obj.section_id
            }
        }

    except HTTPException:
        raise

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Database integrity error while updating student"
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Something went wrong while updating student"
        )


@router.delete("/{student_id}", response_model=MessageResponse)
def delete_student(student_id: int, db: Session = Depends(get_db)):
    try:
        student_obj = db.query(Student).filter(Student.id == student_id).first()

        if not student_obj:
            raise HTTPException(status_code=404, detail="Student not found")

        db.delete(student_obj)
        db.commit()

        return {
            "success": True,
            "message": "Student deleted successfully",
            "data": {
                "student_id": student_id
            }
        }

    except HTTPException:
        raise
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Something went wrong while deleting student"
        )
from sqlalchemy import func

@router.get("/{student_id}/attendance-summary")
def get_student_attendance_summary(student_id: int, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    # Get counts grouped by status
    results = db.query(
        Attendance.status, 
        func.count(Attendance.id)
    ).filter(Attendance.student_id == student_id).group_by(Attendance.status).all()

    summary = {
        "full_name": student.full_name,
        "roll_no": student.roll_no,
        "present": 0,
        "absent": 0,
        "late": 0,
        "total": 0
    }

    for status_code, count in results:
        summary["total"] += count
        
        # Match the single letter codes from your AttendanceCreate model
        if status_code == "P":
            summary["present"] = count
        elif status_code == "A":
            summary["absent"] = count
        elif status_code == "L":
            summary["late"] = count

    return {
        "success": True,
        "data": summary
    }