from pydantic import BaseModel
from datetime import datetime

class SubmissionSchema(BaseModel):
    id: int
    homework_id: int
    student_id: int
    submission_video: str
    created_at: datetime
