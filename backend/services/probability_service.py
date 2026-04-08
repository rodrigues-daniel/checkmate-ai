from typing import List, Dict, Any
from backend.database.connection import get_pool


async def calculate_probability_suggestions(simulation_id: int) -> Dict[str, Any]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        sure_count = await conn.fetchval(
            """
            SELECT COUNT(*) FROM simulation_answers 
            WHERE simulation_id = $1 AND confidence = 'sure'
        """,
            simulation_id,
        )

        doubt_count = await conn.fetchval(
            """
            SELECT COUNT(*) FROM simulation_answers 
            WHERE simulation_id = $1 AND confidence = 'doubt'
        """,
            simulation_id,
        )

        sure_correct = await conn.fetchval(
            """
            SELECT COUNT(*) FROM simulation_answers 
            WHERE simulation_id = $1 AND confidence = 'sure' AND is_correct = true
        """,
            simulation_id,
        )

        total = await conn.fetchval(
            """
            SELECT COUNT(*) FROM simulation_answers 
            WHERE simulation_id = $1
        """,
            simulation_id,
        )

        if sure_count > 0:
            sure_accuracy = sure_correct / sure_count
        else:
            sure_accuracy = 0.5

        total_correct = await conn.fetchval(
            """
            SELECT COUNT(*) FROM simulation_answers 
            WHERE simulation_id = $1 AND is_correct = true
        """,
            simulation_id,
        )

        if total > 0:
            current_ratio = total_correct / total
        else:
            current_ratio = 0.5

        target_ratio = 0.7

        remaining_needed = int(target_ratio * total) - total_correct
        available_doubt = doubt_count

        if available_doubt > 0:
            suggested_correct = min(available_doubt, max(0, remaining_needed))
            suggested_wrong = available_doubt - suggested_correct
        else:
            suggested_correct = 0
            suggested_wrong = 0

        return {
            "sure_count": sure_count,
            "sure_accuracy": round(sure_accuracy * 100, 2),
            "doubt_count": doubt_count,
            "total_answered": total,
            "current_correct": total_correct,
            "target_correct": int(target_ratio * total),
            "suggested_correct_from_doubt": suggested_correct,
            "suggested_wrong_from_doubt": suggested_wrong,
            "recommendation": f"Marque {suggested_correct} como CERTO e {suggested_wrong} como ERRADO entre as questões com dúvida",
        }


async def get_equilibrium_analysis(simulation_id: int) -> Dict[str, Any]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        answers = await conn.fetch(
            """
            SELECT sa.question_id, sa.user_answer, sa.confidence, sa.is_correct,
                   q.correct_answer, d.name as discipline_name
            FROM simulation_answers sa
            JOIN questions q ON sa.question_id = q.id
            JOIN disciplines d ON q.discipline_id = d.id
            WHERE sa.simulation_id = $1
        """,
            simulation_id,
        )

        correct_answers = [a for a in answers if a["is_correct"]]
        wrong_answers = [a for a in answers if not a["is_correct"]]

        doubt_correct = [
            a for a in answers if a["confidence"] == "doubt" and a["is_correct"]
        ]
        doubt_wrong = [
            a for a in answers if a["confidence"] == "doubt" and not a["is_correct"]
        ]

        discipline_correct = {}
        for a in correct_answers:
            disc = a["discipline_name"]
            discipline_correct[disc] = discipline_correct.get(disc, 0) + 1

        return {
            "total_correct": len(correct_answers),
            "total_wrong": len(wrong_answers),
            "doubt_correct": len(doubt_correct),
            "doubt_wrong": len(doubt_wrong),
            "ratio": round(len(correct_answers) / len(answers) * 100, 2)
            if answers
            else 0,
            "discipline_breakdown": discipline_correct,
        }
