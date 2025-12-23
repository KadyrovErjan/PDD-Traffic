from dataclasses import Field
from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime



class UserProfileSchema(BaseModel):
    id: int
    email: EmailStr
    username: str
    password: str
    created_at: datetime

    class Config:
        from_attributes = True


class UserProfileLoginSchema(BaseModel):
    email: EmailStr
    password: str

    class Config:
        from_attributes = True



class CategorySchema(BaseModel):
    category_name: str

    class Config:
        from_attributes = True



class QuestionSchema(BaseModel):
    text: str
    category_id: int
    difficulty: str
    explanation: Optional[str] = None

    class Config:
        from_attributes = True



class AnswerOptionSchema(BaseModel):
    question_id: int
    text: str
    is_correct: bool = False

    class Config:
        from_attributes = True



class ExamSchema(BaseModel):
    user_id: int
    score: int = 0
    status: str = "in_progress"
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    question_id: int

    class Config:
        from_attributes = True



class VideoSchema(BaseModel):
    title: str
    description: Optional[str] = None
    url: str

    class Config:
        from_attributes = True



class AIPredictionLogSchema(BaseModel):
    user_id: int
    image_url: str
    predicted_label: str
    confidence: float
    created_at: datetime

    class Config:
        from_attributes = True



