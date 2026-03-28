from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from db import get_db
from models import Section

router = APIRouter(prefix="/sections", tags=["Sections"])


@router.get("/{class_id}")
def get_sections_by_class(class_id: int, db: Session = Depends(get_db)):
    return db.query(Section).filter(Section.class_id == class_id).all()