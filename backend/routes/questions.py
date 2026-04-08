from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from backend.database.queries import (
    create_question,
    get_questions,
    get_question_by_id,
    save_user_answer,
    get_statistics,
    get_questions_by_discipline,
)
from backend.services.error_pattern_service import (
    create_error_pattern,
    get_error_patterns,
    get_most_frequent_patterns,
)

router = APIRouter()


class QuestionCreate(BaseModel):
    statement: str
    alternatives: Dict[str, str]
    correct_answer: str
    discipline_id: int
    answer_type: Optional[str] = "multiple_choice"


class AnswerSubmit(BaseModel):
    question_id: int
    user_answer: str
    mode: Optional[str] = "practice"


@router.post("/questions")
async def create_question_endpoint(question: QuestionCreate):
    try:
        question_id = await create_question(
            statement=question.statement,
            alternatives=question.alternatives,
            correct_answer=question.correct_answer,
            discipline_id=question.discipline_id,
            answer_type=question.answer_type,
        )
        return {"id": question_id, "message": "Questão criada com sucesso"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/questions")
async def get_questions_endpoint(
    limit: int = 50, offset: int = 0, discipline_id: Optional[int] = None
):
    try:
        questions = await get_questions(limit, offset, discipline_id)
        return questions
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/questions/{question_id}")
async def get_question_endpoint(question_id: int):
    question = await get_question_by_id(question_id)
    if not question:
        raise HTTPException(status_code=404, detail="Questão não encontrada")
    return question


@router.post("/answers")
async def submit_answer(answer: AnswerSubmit):
    try:
        question = await get_question_by_id(answer.question_id)
        if not question:
            raise HTTPException(status_code=404, detail="Questão não encontrada")

        is_correct = answer.user_answer.upper() == question["correct_answer"].upper()

        answer_id = await save_user_answer(
            question_id=answer.question_id,
            user_answer=answer.user_answer.upper(),
            is_correct=is_correct,
            mode=answer.mode,
        )

        if not is_correct:
            await create_error_pattern(
                question_id=answer.question_id,
                user_answer=answer.user_answer.upper(),
                correct_answer=question["correct_answer"].upper(),
                discipline_id=question["discipline_id"],
            )

        return {
            "id": answer_id,
            "correct": is_correct,
            "correct_answer": question["correct_answer"],
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/statistics")
async def get_statistics_endpoint():
    try:
        stats = await get_statistics()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/disciplines")
async def get_disciplines():
    from backend.database.connection import get_pool

    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch("SELECT id, name FROM disciplines ORDER BY name")
        return [dict(r) for r in rows]


@router.get("/massification")
async def massification_endpoint(discipline_id: Optional[int] = None, limit: int = 100):
    try:
        questions = await get_questions_by_discipline(discipline_id, limit)
        stats = await get_statistics()
        return {
            "questions": questions,
            "stats": {
                "total_resolved_today": stats.get("today_answered", 0),
                "accuracy_today": stats.get("today_accuracy", 0),
            },
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/error-patterns")
async def get_error_patterns_endpoint(
    limit: int = 50, discipline_id: Optional[int] = None
):
    try:
        patterns = await get_error_patterns(limit, discipline_id)
        return patterns
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/error-patterns/frequent")
async def get_frequent_patterns_endpoint(limit: int = 10):
    try:
        patterns = await get_most_frequent_patterns(limit)
        return patterns
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
