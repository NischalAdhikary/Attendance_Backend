from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from db import get_db
from models import Class, Section
from schemas import (
    ClassSectionCreate,
    ClassSectionCreateResponse,
    ClassUpdate,
    SectionUpdate,
    MessageResponse,
)

router = APIRouter(prefix="/classes", tags=["Classes"])


@router.get("/", response_model=MessageResponse)
def get_classes(db: Session = Depends(get_db)):
    try:
        records = (
            db.query(Section, Class)
            .join(Class, Section.class_id == Class.id)
            .all()
        )

        data = [
            {
                "id": section.id,  # section id
                "class_id": class_obj.id,
                "class_name": class_obj.name,
                "section_name": section.name,
                "created_at": section.created_at.isoformat() if section.created_at else None,
            }
            for section, class_obj in records
        ]

        return {
            "success": True,
            "message": "Classes fetched successfully" if data else "No classes found",
            "data": data
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Something went wrong while fetching classes"
        )


@router.post("/create-with-section", response_model=ClassSectionCreateResponse)
def create_class_with_section(
    payload: ClassSectionCreate,
    db: Session = Depends(get_db)
):
    class_name = payload.class_name.strip().title()
    section_name = payload.section_name.strip().upper()

    if not class_name:
        raise HTTPException(status_code=400, detail="Class name is required")

    if not section_name:
        raise HTTPException(status_code=400, detail="Section name is required")

    try:
        class_obj = db.query(Class).filter(Class.name == class_name).first()

        if not class_obj:
            class_obj = Class(name=class_name)
            db.add(class_obj)
            db.flush()

        existing_section = (
            db.query(Section)
            .filter(
                Section.class_id == class_obj.id,
                Section.name == section_name
            )
            .first()
        )

        if existing_section:
            db.rollback()
            raise HTTPException(
                status_code=400,
                detail=f"Section '{section_name}' already exists in {class_name}"
            )

        new_section = Section(
            class_id=class_obj.id,
            name=section_name
        )
        db.add(new_section)
        db.commit()
        db.refresh(class_obj)
        db.refresh(new_section)

        return {
            "success": True,
            "message": "Class and section created successfully",
            "data": {
                "id": new_section.id,  # section id
                "class_id": class_obj.id,
                "class_name": class_obj.name,
                "section_name": new_section.name
            }
        }

    except HTTPException:
        raise

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Database integrity error while saving"
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Something went wrong"
        )


@router.put("/{class_id}", response_model=MessageResponse)
def update_class(
    class_id: int,
    payload: ClassUpdate,
    db: Session = Depends(get_db)
):
    class_name = payload.class_name.strip().title()

    if not class_name:
        raise HTTPException(status_code=400, detail="Class name is required")

    try:
        class_obj = db.query(Class).filter(Class.id == class_id).first()

        if not class_obj:
            raise HTTPException(status_code=404, detail="Class not found")

        duplicate_class = (
            db.query(Class)
            .filter(Class.name == class_name, Class.id != class_id)
            .first()
        )

        if duplicate_class:
            raise HTTPException(status_code=400, detail="Class name already exists")

        class_obj.name = class_name
        db.commit()
        db.refresh(class_obj)

        return {
            "success": True,
            "message": "Class updated successfully",
            "data": {
                "class_id": class_obj.id,
                "class_name": class_obj.name
            }
        }

    except HTTPException:
        raise

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Database integrity error while updating class"
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Something went wrong while updating class"
        )


@router.put("/sections/{section_id}", response_model=MessageResponse)
def update_section(
    section_id: int,
    payload: SectionUpdate,
    db: Session = Depends(get_db)
):
    section_name = payload.section_name.strip().upper()

    if not section_name:
        raise HTTPException(status_code=400, detail="Section name is required")

    try:
        section_obj = db.query(Section).filter(Section.id == section_id).first()

        if not section_obj:
            raise HTTPException(status_code=404, detail="Section not found")

        duplicate_section = (
            db.query(Section)
            .filter(
                Section.class_id == section_obj.class_id,
                Section.name == section_name,
                Section.id != section_id
            )
            .first()
        )

        if duplicate_section:
            raise HTTPException(
                status_code=400,
                detail="Section name already exists in this class"
            )

        section_obj.name = section_name
        db.commit()
        db.refresh(section_obj)

        return {
            "success": True,
            "message": "Section updated successfully",
            "data": {
                "section_id": section_obj.id,
                "class_id": section_obj.class_id,
                "section_name": section_obj.name
            }
        }

    except HTTPException:
        raise

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Database integrity error while updating section"
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Something went wrong while updating section"
        )


@router.delete("/{class_id}", response_model=MessageResponse)
def delete_class(class_id: int, db: Session = Depends(get_db)):
    try:
        class_obj = db.query(Class).filter(Class.id == class_id).first()

        if not class_obj:
            raise HTTPException(status_code=404, detail="Class not found")

        db.delete(class_obj)
        db.commit()

        return {
            "success": True,
            "message": "Class deleted successfully",
            "data": {
                "class_id": class_id
            }
        }

    except HTTPException:
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Something went wrong while deleting class"
        )


@router.delete("/sections/{section_id}", response_model=MessageResponse)
def delete_section(section_id: int, db: Session = Depends(get_db)):
    try:
        section_obj = db.query(Section).filter(Section.id == section_id).first()

        if not section_obj:
            raise HTTPException(status_code=404, detail="Section not found")

        db.delete(section_obj)
        db.commit()

        return {
            "success": True,
            "message": "Section deleted successfully",
            "data": {
                "section_id": section_id
            }
        }

    except HTTPException:
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Something went wrong while deleting section"
        )