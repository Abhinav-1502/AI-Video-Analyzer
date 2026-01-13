from pydantic import BaseModel

class GradeSchema(BaseModel):
    submission_id: int
    student_id: int
    grade_rubrics: str
    grade_report: str
    total_marks: float
    fluency: float
    grammar: float
    vocabulary: float
    articulation: float
