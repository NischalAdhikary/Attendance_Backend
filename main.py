from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from db import Base, engine
from routers.class_router import router as class_router
from routers.section_router import router as section_router
from routers.student_router import router as student_router
from routers.attendance_router import router as attendance_router
from routers.dashboard_router import router as dashboard_router

app = FastAPI()

Base.metadata.create_all(bind=engine)

app.add_middleware(
    CORSMiddleware,
   allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(class_router)
app.include_router(section_router)
app.include_router(student_router)
app.include_router(attendance_router)
app.include_router(dashboard_router)


@app.get("/")
def home():
    return {"message": "School Attendance API running"}