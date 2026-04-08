import asyncpg
from typing import List, Dict, Any, Optional
from backend.database.connection import get_pool


async def create_question(
    statement: str,
    alternatives: Dict[str, str],
    correct_answer: str,
    discipline_id: int,
    answer_type: str = "multiple_choice",
) -> int:
    pool = await get_pool()
    async with pool.acquire() as conn:
        result = await conn.fetchrow(
            """
            INSERT INTO questions (statement, alternatives, correct_answer, discipline_id, answer_type)
            VALUES ($1, $2, $3, $4, $5)
            RETURNING id
            """,
            statement,
            asyncpg.json(alternatives),
            correct_answer,
            discipline_id,
            answer_type,
        )
        return result["id"]


async def get_questions(
    limit: int = 50, offset: int = 0, discipline_id: Optional[int] = None
) -> List[Dict[str, Any]]:
    pool = await get_pool()
    query = """
        SELECT q.id, q.statement, q.alternatives, q.correct_answer, q.answer_type,
               d.name as discipline_name, q.created_at
        FROM questions q
        JOIN disciplines d ON q.discipline_id = d.id
    """
    params = [limit, offset]

    if discipline_id:
        query += " WHERE q.discipline_id = $3"
        params.append(discipline_id)

    query += " ORDER BY RANDOM() LIMIT $1 OFFSET $2"

    async with pool.acquire() as conn:
        rows = await conn.fetch(query, *params)
        return [dict(r) for r in rows]


async def get_question_by_id(question_id: int) -> Optional[Dict[str, Any]]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            SELECT q.id, q.statement, q.alternatives, q.correct_answer, q.answer_type,
                   d.name as discipline_name, q.discipline_id
            FROM questions q
            JOIN disciplines d ON q.discipline_id = d.id
            WHERE q.id = $1
            """,
            question_id,
        )
        return dict(row) if row else None


async def save_user_answer(
    question_id: int, user_answer: str, is_correct: bool, mode: str = "practice"
) -> int:
    pool = await get_pool()
    async with pool.acquire() as conn:
        result = await conn.fetchrow(
            """
            INSERT INTO user_answers (question_id, user_answer, is_correct, mode)
            VALUES ($1, $2, $3, $4)
            RETURNING id
            """,
            question_id,
            user_answer,
            is_correct,
            mode,
        )
        return result["id"]


async def get_statistics() -> Dict[str, Any]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        total = await conn.fetchval("SELECT COUNT(*) FROM questions")
        answered = await conn.fetchval("SELECT COUNT(*) FROM user_answers")
        correct = await conn.fetchval("SELECT COUNT(*) FROM user_answers WHERE is_correct = true")

        today = await conn.fetchval("""
            SELECT COUNT(*) FROM user_answers 
            WHERE DATE(answered_at) = CURRENT_DATE
        """)
        today_correct = await conn.fetchval("""
            SELECT COUNT(*) FROM user_answers 
            WHERE DATE(answered_at) = CURRENT_DATE AND is_correct = true
        """)

        discipline_stats = await conn.fetch("""
            SELECT d.name, COUNT(ua.id) as total, 
                   SUM(CASE WHEN ua.is_correct THEN 1 ELSE 0 END) as correct
            FROM disciplines d
            LEFT JOIN questions q ON q.discipline_id = d.id
            LEFT JOIN user_answers ua ON ua.question_id = q.id
            GROUP BY d.id, d.name
            ORDER BY total DESC
        """)

        return {
            "total_questions": total,
            "total_answered": answered,
            "total_correct": correct,
            "accuracy_rate": round(correct / answered * 100, 2) if answered > 0 else 0,
            "today_answered": today,
            "today_correct": today_correct,
            "today_accuracy": round(today_correct / today * 100, 2) if today > 0 else 0,
            "discipline_stats": [dict(r) for r in discipline_stats],
        }


async def get_questions_by_discipline(discipline_id: int, limit: int = 100) -> List[Dict[str, Any]]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            """
            SELECT q.id, q.statement, q.alternatives, q.correct_answer, q.answer_type,
                   d.name as discipline_name
            FROM questions q
            JOIN disciplines d ON q.discipline_id = d.id
            WHERE q.discipline_id = $1
            ORDER BY RANDOM()
            LIMIT $2
            """,
            discipline_id,
            limit,
        )
        return [dict(r) for r in rows]
