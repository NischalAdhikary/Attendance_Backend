from sqlalchemy import Column, Integer, String, Date, Text, TIMESTAMP, ForeignKey, CHAR, func, UniqueConstraint
from sqlalchemy.orm import relationship
from db import Base


class Class(Base):
    __tablename__ = "classes"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now(), nullable=False)

    sections = relationship("Section", back_populates="class_obj", cascade="all, delete")


class Section(Base):
    __tablename__ = "sections"

    id = Column(Integer, primary_key=True, index=True)
    class_id = Column(Integer, ForeignKey("classes.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(10), nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now(), nullable=False)

    class_obj = relationship("Class", back_populates="sections")
    students = relationship("Student", back_populates="section", cascade="all, delete")

    __table_args__ = (
        UniqueConstraint("class_id", "name", name="uq_class_section"),
    )


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    section_id = Column(Integer, ForeignKey("sections.id", ondelete="CASCADE"), nullable=False)
    full_name = Column(String(100), nullable=False)
    roll_no = Column(Integer, nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now(), nullable=False)

    section = relationship("Section", back_populates="students")
    attendance_records = relationship("Attendance", back_populates="student", cascade="all, delete")

    __table_args__ = (
        UniqueConstraint("section_id", "roll_no", name="uq_section_roll"),
    )


class Attendance(Base):
    __tablename__ = "attendance"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    date = Column(Date, nullable=False)
    status = Column(CHAR(1), nullable=False)
    note = Column(Text, nullable=False, default="")
    created_at = Column(TIMESTAMP, server_default=func.now(), nullable=False)

    student = relationship("Student", back_populates="attendance_records")

    __table_args__ = (
        UniqueConstraint("student_id", "date", name="uq_student_attendance_date"),
    )