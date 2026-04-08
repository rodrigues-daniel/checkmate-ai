from typing import List, Dict, Any, Optional
from datetime import date, timedelta
from backend.database.connection import get_pool


async def create_review_item(
    question_id: int, review_date: date, keywords: List[str], priority: str = "normal"
) -> int:
    pool = await get_pool()
    async with pool.acquire() as conn:
        result = await conn.fetchrow(
            """
            INSERT INTO review_items (question_id, review_date, keywords, priority)
            VALUES ($1, $2, $3, $4)
            RETURNING id
            """,
            question_id,
            review_date,
            keywords,
            priority,
        )
        return result["id"]


async def get_review_items(
    review_date: Optional[date] = None, keywords: Optional[List[str]] = None
) -> List[Dict[str, Any]]:
    pool = await get_pool()

    query = """
        SELECT ri.id, ri.review_date, ri.keywords, ri.priority, ri.reviewed,
               q.id as question_id, q.statement, q.alternatives, q.correct_answer,
               d.name as discipline_name
        FROM review_items ri
        JOIN questions q ON ri.question_id = q.id
        JOIN disciplines d ON q.discipline_id = d.id
        WHERE 1=1
    """

    params = []
    if review_date:
        params.append(review_date)
        query += f" AND ri.review_date = ${len(params)}"

    if keywords:
        for kw in keywords:
            params.append(f"%{kw}%")
            query += f" AND q.statement LIKE ${len(params)}"

    query += " ORDER BY ri.priority DESC, ri.review_date ASC"

    async with pool.acquire() as conn:
        rows = await conn.fetch(query, *params)
        return [dict(r) for r in rows]


async def mark_reviewed(review_item_id: int) -> None:
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            "UPDATE review_items SET reviewed = true WHERE id = $1", review_item_id
        )


async def get_upcoming_reviews(days: int = 7) -> List[Dict[str, Any]]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            """
            SELECT ri.id, ri.review_date, ri.keywords, ri.priority,
                   q.id as question_id, q.statement, q.correct_answer,
                   d.name as discipline_name
            FROM review_items ri
            JOIN questions q ON ri.question_id = q.id
            JOIN disciplines d ON q.discipline_id = d.id
            WHERE ri.review_date <= CURRENT_DATE + $1 AND ri.reviewed = false
            ORDER BY ri.review_date, ri.priority DESC
        """,
            days,
        )
        return [dict(r) for r in rows]


async def get_questions_by_keywords(
    keyword: str, discipline_id: Optional[int] = None
) -> List[Dict[str, Any]]:
    pool = await get_pool()

    query = """
        SELECT q.id, q.statement, q.alternatives, q.correct_answer, d.name as discipline_name
        FROM questions q
        JOIN disciplines d ON q.discipline_id = d.id
        WHERE q.statement ILIKE $1
    """
    params = [f"%{keyword}%"]

    if discipline_id:
        params.append(discipline_id)
        query += f" AND q.discipline_id = ${len(params)}"

    async with pool.acquire() as conn:
        rows = await conn.fetch(query, *params)
        return [dict(r) for r in rows]


async def create_bulk_review_items(items: List[Dict[str, Any]]) -> int:
    pool = await get_pool()
    count = 0
    async with pool.acquire() as conn:
        for item in items:
            await conn.execute(
                """
                INSERT INTO review_items (question_id, review_date, keywords, priority)
                VALUES ($1, $2, $3, $4)
                """,
                item["question_id"],
                item["review_date"],
                item.get("keywords", []),
                item.get("priority", "normal"),
            )
            count += 1
    return count


async def get_keyword_highlights() -> List[Dict[str, str]]:
    keywords = [
        "15 dias",
        "30 dias",
        "45 dias",
        "60 dias",
        "90 dias",
        "Tribunal",
        "Ministério",
        "Governo",
        "Poder",
        "Competência",
        "Responsabilidade",
        "Gestão",
        "Orçamento",
        "Recurso",
        "Despesa",
        "Contrato",
        "Licitação",
        "Processo",
        "Decisão",
        "Recurso",
    ]
    return [{"keyword": kw, "description": f"Palavra-chave: {kw}"} for kw in keywords]
