from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session

from database import engine, get_db
from model import Base
from schema import *
from service import (
    create_classroom,
    create_student,
    get_classroom_detail,
    transfer_student
)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Classroom Student API")


@app.post("/classrooms")
def add_classroom(
    data: ClassroomCreate,
    db: Session = Depends(get_db)
):
    return create_classroom(db, data)


@app.post("/students",response_model=StudentResponse)
def add_student(data: StudentCreate,db: Session = Depends(get_db)):
    return create_student(db, data)


@app.get("/classrooms/{classroom_id}",response_model=ClassroomDetailResponse)
def classroom_detail(classroom_id: int,db: Session = Depends(get_db)):
    return get_classroom_detail(db, classroom_id)


@app.put("/students/{student_id}/transfer",response_model=StudentResponse)
def transfer(student_id: int,data: TransferClassRequest,db: Session = Depends(get_db)):
    return transfer_student(db, student_id, data)