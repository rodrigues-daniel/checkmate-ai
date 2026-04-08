from typing import List, Dict, Any, Optional
from backend.database.connection import get_pool
from backend.services.ollama_service import analyze_error_with_ai


async def create_error_pattern(
    question_id: int, user_answer: str, correct_answer: str, discipline_id: int
) -> int:
    pool = await get_pool()

    question_data = await pool.fetchrow(
        "SELECT statement, alternatives FROM questions WHERE id = $1", question_id
    )

    discipline_data = await pool.fetchrow(
        "SELECT name FROM disciplines WHERE id = $1", discipline_id
    )

    statement = question_data["statement"]
    alternatives = dict(question_data["alternatives"])
    discipline = discipline_data["name"] if discipline_data else "Unknown"

    pattern = await analyze_error_with_ai(
        statement, alternatives, correct_answer, user_answer, discipline
    )

    async with pool.acquire() as conn:
        result = await conn.fetchrow(
            """
            INSERT INTO error_patterns (question_id, user_answer, correct_answer, pattern_description, discipline_id)
            VALUES ($1, $2, $3, $4, $5)
            RETURNING id
            """,
            question_id,
            user_answer,
            correct_answer,
            pattern,
            discipline_id,
        )
        return result["id"]


async def get_error_patterns(
    limit: int = 50, discipline_id: Optional[int] = None
) -> List[Dict[str, Any]]:
    pool = await get_pool()
    query = """
        SELECT ep.id, ep.pattern_description, ep.created_at,
               q.statement, q.alternatives, q.correct_answer,
               d.name as discipline_name
        FROM error_patterns ep
        JOIN questions q ON ep.question_id = q.id
        JOIN disciplines d ON ep.discipline_id = d.id
    """

    params = [limit]
    if discipline_id:
        query += " WHERE ep.discipline_id = $2"
        params.append(discipline_id)

    query += " ORDER BY ep.created_at DESC LIMIT $1"

    async with pool.acquire() as conn:
        rows = await conn.fetch(query, *params)
        return [dict(r) for r in rows]


async def get_most_frequent_patterns(limit: int = 10) -> List[Dict[str, Any]]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            """
            SELECT pattern_description, COUNT(*) as count, d.name as discipline_name
            FROM error_patterns ep
            JOIN disciplines d ON ep.discipline_id = d.id
            GROUP BY pattern_description, d.name
            ORDER BY count DESC
            LIMIT $1
        """,
            limit,
        )
        return [dict(r) for r in rows]


async def get_patterns_by_discipline(discipline_id: int) -> List[Dict[str, Any]]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            """
            SELECT pattern_description, COUNT(*) as count
            FROM error_patterns
            WHERE discipline_id = $1
            GROUP BY pattern_description
            ORDER BY count DESC
        """,
            discipline_id,
        )
        return [dict(r) for r in rows]
