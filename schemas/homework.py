from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class HomeworkSchema(BaseModel):
    id: int
    title: str
    description: str
    coord: Optional[str] = None
    ref_video: Optional[str] = None
    ref_document: Optional[str] = None
    ref_chapter_id: int
    assigned_teacher_id: int
    posted_by_teacher_id: int
    isPosted: bool
    created_at: datetime
