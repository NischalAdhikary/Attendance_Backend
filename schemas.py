from pydantic import BaseModel, Field
from datetime import date
from typing import Optional, Any

# --- Attendance Schemas ---
class AttendanceCreate(BaseModel):
    student_id: int
    status: str
    note: str = ""

class AttendanceSummaryResponse(BaseModel):
    present: int
    absent: int
    late: int
    total: int

# --- Class & Section Schemas ---
class ClassSectionCreate(BaseModel):
    class_name: str = Field(..., min_length=1, max_length=50)
    section_name: str = Field(..., min_length=1, max_length=10)

class ClassSectionCreateResponse(BaseModel):
    success: bool
    message: str
    data: dict

class ClassUpdate(BaseModel):
    class_name: str = Field(..., min_length=1, max_length=50)

class SectionUpdate(BaseModel):
    section_name: str = Field(..., min_length=1, max_length=10)

# --- Student Schemas ---
class StudentCreate(BaseModel):
    section_id: int
    full_name: str = Field(..., min_length=1, max_length=100)
    roll_no: int = Field(..., gt=0)

class StudentUpdate(BaseModel):
    section_id: int
    full_name: str = Field(..., min_length=1, max_length=100)
    roll_no: int = Field(..., gt=0)

# --- Common Response Schema ---
class MessageResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Any] = None
    
    
class AttendanceSummaryResponse(BaseModel):
    present: int
    absent: int
    late: int
    total: int
class StudentAttendanceSummaryData(BaseModel):
    student_id: int
    full_name: str
    roll_no: int
    present: int
    absent: int
    late: int
    total: int

class AttendanceSummaryMessageResponse(BaseModel):
    success: bool
    message: str
    data: AttendanceSummaryData