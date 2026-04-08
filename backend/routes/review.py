from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from datetime import date
from backend.services.review_service import (
    create_review_item,
    get_review_items,
    mark_reviewed,
    get_upcoming_reviews,
    get_questions_by_keywords,
    get_keyword_highlights,
)

router = APIRouter()


class ReviewItemCreate(BaseModel):
    question_id: int
    review_date: date
    keywords: List[str]
    priority: str = "normal"


class KeywordSearch(BaseModel):
    keyword: str
    discipline_id: Optional[int] = None


@router.post("/review/items")
async def create_review_item_endpoint(item: ReviewItemCreate):
    try:
        item_id = await create_review_item(
            question_id=item.question_id,
            review_date=item.review_date,
            keywords=item.keywords,
            priority=item.priority,
        )
        return {"id": item_id, "message": "Item de revisão criado"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/review/items")
async def get_review_items_endpoint(
    review_date: Optional[str] = None, keyword: Optional[str] = None
):
    try:
        parsed_date = None
        if review_date:
            parsed_date = date.fromisoformat(review_date)

        keywords = [keyword] if keyword else None
        items = await get_review_items(parsed_date, keywords)
        return items
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/review/items/{item_id}")
async def mark_reviewed_endpoint(item_id: int):
    try:
        await mark_reviewed(item_id)
        return {"message": "Marcado como revisado"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/review/upcoming")
async def get_upcoming_reviews_endpoint(days: int = 7):
    try:
        reviews = await get_upcoming_reviews(days)
        return reviews
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/review/search")
async def search_by_keyword(search: KeywordSearch):
    try:
        questions = await get_questions_by_keywords(
            keyword=search.keyword, discipline_id=search.discipline_id
        )
        return questions
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/review/keywords")
async def get_keywords_endpoint():
    try:
        keywords = await get_keyword_highlights()
        return keywords
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
