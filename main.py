from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Annotated
import models
from database import engine, SessionLocal
from sqlalchemy.orm import Session

app = FastAPI()
models.Base.metadata.create_all(bind=engine)


class ChoiceBase(BaseModel):
    choice_text: str
    is_correct: bool


class QuestionBase(BaseModel):
    question_text: str
    choices: List[ChoiceBase]


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]


@app.post("/questions/")
def create_cquestion(question: QuestionBase, db: db_dependency):
    dq_question = models.Questions(question_text=question.question_text)
    db.add(dq_question)
    db.commit()
    db.refresh(dq_question)
    for choice in question.choices:
        new_choice = models.Choices(
            choice_text=choice.choice_text, is_correct=choice.is_correct, question_id=dq_question.id)
        db.add(new_choice)
    db.commit()
    return dq_question


@app.get("/question/{question_id}")
async def get_question(question_id: int, db: db_dependency):
    result = db.query(models.Questions).filter(
        models.Questions.id == question_id).first()
    if not result:
        HTTPException(status_code=400, details='Question is not found')

    return result


@app.get("/choices/{question_id}")
async def read_choices(question_id: int, db: db_dependency):
    choices = db.query(models.Choices).filter(
        models.Choices.question_id == question_id).all()

    if not choices:
        HTTPException(status_code=400, details='Choice is not found')

    return choices
