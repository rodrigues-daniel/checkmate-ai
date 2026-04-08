from typing import List, Dict, Any, Optional
from backend.database.connection import get_pool


async def create_simulation(name: str, total_questions: int) -> int:
    pool = await get_pool()
    async with pool.acquire() as conn:
        result = await conn.fetchrow(
            """
            INSERT INTO simulations (name, total_questions)
            VALUES ($1, $2)
            RETURNING id
            """,
            name,
            total_questions,
        )
        return result["id"]


async def get_simulation_questions(count: int = 120) -> List[Dict[str, Any]]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            """
            SELECT q.id, q.statement, q.alternatives, q.correct_answer, q.answer_type,
                   d.name as discipline_name
            FROM questions q
            JOIN disciplines d ON q.discipline_id = d.id
            ORDER BY RANDOM()
            LIMIT $1
            """,
            count,
        )
        return [dict(r) for r in rows]


async def save_simulation_answer(
    simulation_id: int, question_id: int, user_answer: str, confidence: str
) -> int:
    pool = await get_pool()
    async with pool.acquire() as conn:
        correct_answer = await conn.fetchval(
            "SELECT correct_answer FROM questions WHERE id = $1", question_id
        )
        is_correct = user_answer == correct_answer

        result = await conn.fetchrow(
            """
            INSERT INTO simulation_answers (simulation_id, question_id, user_answer, confidence, is_correct)
            VALUES ($1, $2, $3, $4, $5)
            RETURNING id
            """,
            simulation_id,
            question_id,
            user_answer,
            confidence,
            is_correct,
        )
        return result["id"]


async def complete_simulation(simulation_id: int) -> None:
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            """
            UPDATE simulations 
            SET status = 'completed', completed_at = CURRENT_TIMESTAMP
            WHERE id = $1
            """,
            simulation_id,
        )


async def get_simulation_results(simulation_id: int) -> Dict[str, Any]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        total = await conn.fetchval(
            "SELECT COUNT(*) FROM simulation_answers WHERE simulation_id = $1",
            simulation_id,
        )
        correct = await conn.fetchval(
            "SELECT COUNT(*) FROM simulation_answers WHERE simulation_id = $1 AND is_correct = true",
            simulation_id,
        )

        sure = await conn.fetchval(
            "SELECT COUNT(*) FROM simulation_answers WHERE simulation_id = $1 AND confidence = 'sure'",
            simulation_id,
        )
        sure_correct = await conn.fetchval(
            "SELECT COUNT(*) FROM simulation_answers WHERE simulation_id = $1 AND confidence = 'sure' AND is_correct = true",
            simulation_id,
        )

        doubt = await conn.fetchval(
            "SELECT COUNT(*) FROM simulation_answers WHERE simulation_id = $1 AND confidence = 'doubt'",
            simulation_id,
        )

        answers = await conn.fetch(
            """
            SELECT sa.question_id, sa.user_answer, sa.confidence, sa.is_correct,
                   q.statement, q.alternatives, q.correct_answer
            FROM simulation_answers sa
            JOIN questions q ON sa.question_id = q.id
            WHERE sa.simulation_id = $1
            ORDER BY sa.answered_at
        """,
            simulation_id,
        )

        return {
            "total": total,
            "correct": correct,
            "accuracy": round(correct / total * 100, 2) if total > 0 else 0,
            "sure_count": sure,
            "sure_correct": sure_correct,
            "sure_accuracy": round(sure_correct / sure * 100, 2) if sure > 0 else 0,
            "doubt_count": doubt,
            "answers": [dict(a) for a in answers],
        }


async def get_pending_questions(answered_ids: List[int]) -> List[Dict[str, Any]]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        if not answered_ids:
            rows = await conn.fetch(
                """
                SELECT q.id, q.statement, q.alternatives, q.correct_answer, q.answer_type,
                       d.name as discipline_name
                FROM questions q
                JOIN disciplines d ON q.discipline_id = d.id
                ORDER BY RANDOM()
                LIMIT 120
                """
            )
        else:
            placeholders = ",".join([f"${i + 1}" for i in range(len(answered_ids))])
            rows = await conn.fetch(
                f"""
                SELECT q.id, q.statement, q.alternatives, q.correct_answer, q.answer_type,
                       d.name as discipline_name
                FROM questions q
                JOIN disciplines d ON q.discipline_id = d.id
                WHERE q.id NOT IN ({placeholders})
                ORDER BY RANDOM()
                LIMIT 120
                """,
                *answered_ids,
            )
        return [dict(r) for r in rows]
