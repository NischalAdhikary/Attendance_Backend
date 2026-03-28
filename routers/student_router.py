from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from db import get_db
from models import Student, Section, Class
from schemas import StudentCreate, StudentUpdate, MessageResponse

router = APIRouter(prefix="/students", tags=["Students"])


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

# Fixed: Removed the leading spaces and aligned the decorator with the function
@router.get("/section/{section_id}", response_model=MessageResponse)
def get_students_by_section(section_id: int, db: Session = Depends(get_db)):
    try:
        # Fetch only students belonging to the specific section
        records = (
            db.query(Student)
            .filter(Student.section_id == section_id)
            .order_by(Student.roll_no)
            .all()
        )

        # Map the database objects to a clean dictionary list
        data = [
            {
                "id": s.id,
                "full_name": s.full_name,
                "roll_no": s.roll_no,
                "section_id": s.section_id,
                "created_at": s.created_at.isoformat() if s.created_at else None,
            }
            for s in records
        ]

        return {
            "success": True,
            "message": f"Fetched {len(data)} students" if data else "No students found in this section",
            "data": data
        }

    except Exception as e:      
        print(f"Error: {e}") 
        raise HTTPException(
            status_code=500,
            detail="Something went wrong while fetching students for this section"
        )