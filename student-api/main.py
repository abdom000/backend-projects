from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from database import get_db
from models import Student, Grade
from schemas import StudentCreate, AddPoints, GradeRequest, StudentResponse, GroupStat

app = FastAPI()


@app.post("/student", response_model=StudentResponse)
async def create_student(data: StudentCreate, db: AsyncSession = Depends(get_db)):
    student = Student(
        name=data.name,
        group=data.group,
        points=data.initial_points
    )
    db.add(student)
    await db.commit()
    await db.refresh(student)
    return student


@app.post("/add_points")
async def add_points(data: AddPoints, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Student).where(Student.id == data.student_id))
    student = result.scalar_one_or_none()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    student.points += data.points
    await db.commit()
    return {"student_id": student.id, "total_points": student.points}


@app.post("/grade")
async def assign_grade(data: GradeRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Student).where(Student.id == data.student_id))
    student = result.scalar_one_or_none()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    existing = await db.execute(select(Grade).where(Grade.student_id == data.student_id))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Grade already exists")
    grade_value = 5 if student.points >= 86 else 2
    grade = Grade(student_id=student.id, grade=grade_value)
    db.add(grade)
    await db.commit()
    return {"student_id": student.id, "grade": grade_value}


@app.get("/stat", response_model=list[GroupStat])
async def get_stat(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(
            Student.group,
            func.avg(Student.points).label("average_points"),
            func.avg(Grade.grade).label("average_grade")
        )
        .join(Grade, Grade.student_id == Student.id, isouter=True)
        .group_by(Student.group)
    )
    rows = result.all()
    return [
        GroupStat(
            group=row.group,
            average_points=round(row.average_points or 0, 2),
            average_grade=round(row.average_grade or 0, 2)
        )
        for row in rows
    ]