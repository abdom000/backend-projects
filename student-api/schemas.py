from pydantic import BaseModel

class StudentCreate(BaseModel):
    name: str
    group: str
    initial_points: int

class AddPoints(BaseModel):
    student_id: int
    points: int

class GradeRequest(BaseModel):
    student_id: int

class StudentResponse(BaseModel):
    id: int
    name: str
    group: str
    points: int

    class Config:
        from_attributes = True

class GroupStat(BaseModel):
    group: str
    average_points: float
    average_grade: float