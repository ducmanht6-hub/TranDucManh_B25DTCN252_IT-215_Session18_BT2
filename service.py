from fastapi import HTTPException
from sqlalchemy.orm import Session

from model import Classroom, Student
from schema import ClassroomCreate, StudentCreate, TransferClassRequest


def create_classroom(db: Session, data: ClassroomCreate):
    classroom = Classroom(
        class_name=data.class_name,
        status=data.status,
        capacity=data.capacity
    )

    db.add(classroom)
    db.commit()
    db.refresh(classroom)

    return classroom


def create_student(db: Session, data: StudentCreate):

    classroom = (db.query(Classroom).filter(Classroom.id == data.classroom_id).first())

    if classroom is None:
        raise HTTPException(404, "Lớp học không tồn tại")

    if classroom.status == "CLOSED":
        raise HTTPException(400, "Lớp học đã đóng")

    current_count = (db.query(Student).filter(Student.classroom_id == data.classroom_id).count())

    if current_count >= classroom.capacity:
        raise HTTPException(400, "Lớp học đã đủ sinh viên")

    student = Student(
        student_code=data.student_code,
        full_name=data.full_name,
        classroom_id=data.classroom_id
    )

    db.add(student)
    db.commit()
    db.refresh(student)

    return student


def get_classroom_detail(db: Session, classroom_id: int):

    classroom = (db.query(Classroom).filter(Classroom.id == classroom_id).first())

    if classroom is None:
        raise HTTPException(404, "Lớp học không tồn tại")

    students = (db.query(Student).filter(Student.classroom_id == classroom_id).order_by(Student.id).all())

    return {
        "id": classroom.id,
        "class_name": classroom.class_name,
        "status": classroom.status,
        "capacity": classroom.capacity,
        "students": students
    }


def transfer_student(db: Session,student_id: int,data: TransferClassRequest):

    student = (
        db.query(Student)
        .filter(Student.id == student_id)
        .first()
    )

    if student is None:
        raise HTTPException(404, "Sinh viên không tồn tại")

    classroom = (db.query(Classroom).filter(Classroom.id == data.new_classroom_id).first())

    if classroom is None:
        raise HTTPException(404, "Lớp học không tồn tại")

    if classroom.status == "CLOSED":
        raise HTTPException(400, "Lớp học đã đóng")

    current_count = (db.query(Student).filter(Student.classroom_id == data.new_classroom_id).count())

    if current_count >= classroom.capacity:
        raise HTTPException(400, "Lớp học đã đủ sinh viên")

    student.classroom_id = data.new_classroom_id

    db.commit()
    db.refresh(student)

    return student