from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from pdd_app.db.database import SessionLocale
from pdd_app.db.models import Question, AnswerOption
from pdd_app.db.schema import QuestionSchema


question_router = APIRouter(prefix="/questions", tags=["Questions"])


def get_db():
    db = SessionLocale()
    try:
        yield db
    finally:
        db.close()


@question_router.get("/")
def question_list(
    category: Optional[int] = Query(None),
    difficulty: Optional[str] = Query(None),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    query = db.query(Question)

    if category:
        query = query.filter(Question.category_id == category)

    if difficulty:
        query = query.filter(Question.difficulty == difficulty)

    questions = query.offset(offset).limit(limit).all()

    return {
        "items": [
            {
                "id": q.id,
                "text": q.text,
                "options": [
                    {"id": a.id, "text": a.text}
                    for a in q.answers
                ]
            }
            for q in questions
        ]
    }


@question_router.get("/{question_id}")
def question_detail(
    question_id: int,
    db: Session = Depends(get_db)
):
    question = (
        db.query(Question)
        .filter(Question.id == question_id)
        .first()
    )

    if question is None:
        raise HTTPException(status_code=404, detail="Вопрос не найден")

    correct_option = None
    for answer in question.answers:
        if answer.is_correct:
            correct_option = answer.id
            break

    return {
        "id": question.id,
        "text": question.text,
        "explanation": question.explanation,
        "correct_option_id": correct_option
    }