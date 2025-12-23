from .database import Base
from sqlalchemy import Integer, String, Text, DateTime, ForeignKey, Float, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from enum import Enum as PyEnum
from typing import List, Optional
from passlib.hash import bcrypt
from passlib.context import CryptContext


class CategoryType(PyEnum):
    WARNING = "предупреждающие"
    PRIORITY = "приоритета"
    PROHIBITORY = "запрещающие"
    MANDATORY = "предписывающие"
    SPECIAL_MANDATORY = "особого предписания"
    INFORMATION = "информационные"
    SERVICE = "сервисные"
    ADDITIONAL_INFO = "с дополнительной информацией"


class DifficultyLevel(PyEnum):
    EASY = "easy"
    MEDIUM = "medium"
    ADVANCED = "advanced"


class ExamStatus(PyEnum):
    IN_PROGRESS = "in_progress"
    FINISHED = "finished"


class UserProfile(Base):
    __tablename__ = "user_profile"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    username: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    exams: Mapped[List["Exam"]] = relationship(back_populates="user")
    ai_logs: Mapped[List["AIPredictionLog"]] = relationship(back_populates="user")
    refresh_tokens: Mapped[List["RefreshToken"]] = relationship(back_populates="user", cascade="all, delete-orphan")

    pwd_context = CryptContext(
        schemes=["bcrypt"],
        deprecated="auto"
    )

    def set_passwords(self, password: str):
        self.password = bcrypt.hash(password)

    def check_password(self, password: str):
        return bcrypt.verify(password, self.password)

    def __repr__(self):
        return f'{self.username}'


class RefreshToken(Base):
    __tablename__ = "refresh_token"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    token: Mapped[str] = mapped_column(String, unique=True, nullable=True)
    created_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    user_id: Mapped[int] = mapped_column(ForeignKey('user_profile.id'))  # исправлено название таблицы

    user: Mapped['UserProfile'] = relationship('UserProfile', back_populates='refresh_tokens')



class Category(Base):
    __tablename__ = "category"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    category_name: Mapped[CategoryType] = mapped_column(Enum(CategoryType), nullable=False, unique=True)
    questions: Mapped[List["Question"]] = relationship(back_populates="category")


class Question(Base):
    __tablename__ = "question"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    text: Mapped[str] = mapped_column(Text, nullable=False)
    explanation: Mapped[Optional[str]] = mapped_column(Text)
    difficulty: Mapped[DifficultyLevel] = mapped_column(Enum(DifficultyLevel), nullable=False)

    category_id: Mapped[int] = mapped_column(ForeignKey("category.id"))
    category: Mapped["Category"] = relationship(back_populates="questions")

    answers: Mapped[List["AnswerOption"]] = relationship(back_populates="question", cascade="all, delete-orphan")


class AnswerOption(Base):
    __tablename__ = "answer_option"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    is_correct: Mapped[bool] = mapped_column(default=False)

    question_id: Mapped[int] = mapped_column(ForeignKey("question.id"))
    question: Mapped["Question"] = relationship(back_populates="answers")


class Exam(Base):
    __tablename__ = "exam"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user_profile.id"))
    score: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[ExamStatus] = mapped_column(Enum(ExamStatus), default=ExamStatus.IN_PROGRESS)
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime)

    question_id: Mapped[int] = mapped_column(ForeignKey("question.id"))

    user: Mapped["UserProfile"] = relationship(back_populates="exams")
    question: Mapped["Question"] = relationship()



class Video(Base):
    __tablename__ = "video"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    url: Mapped[str] = mapped_column(String(500), nullable=False)


class AIPredictionLog(Base):
    __tablename__ = "ai_prediction_log"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user_profile.id"))
    image_url: Mapped[str] = mapped_column(String(500), nullable=False)
    predicted_label: Mapped[str] = mapped_column(String(100), nullable=False)
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user: Mapped["UserProfile"] = relationship(back_populates="ai_logs")
