from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from backend.services.simulation_service import (
    create_simulation,
    get_simulation_questions,
    save_simulation_answer,
    complete_simulation,
    get_simulation_results,
    get_pending_questions,
)
from backend.services.probability_service import (
    calculate_probability_suggestions,
    get_equilibrium_analysis,
)

router = APIRouter()


class SimulationStart(BaseModel):
    name: str
    question_count: Optional[int] = 120


class SimulationAnswer(BaseModel):
    simulation_id: int
    question_id: int
    user_answer: str
    confidence: str


@router.post("/simulations")
async def start_simulation(simulation: SimulationStart):
    try:
        simulation_id = await create_simulation(
            name=simulation.name, total_questions=simulation.question_count
        )
        questions = await get_simulation_questions(simulation.question_count)
        return {"simulation_id": simulation_id, "questions": questions}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/simulations/answers")
async def submit_simulation_answer(answer: SimulationAnswer):
    try:
        if answer.confidence not in ["sure", "doubt"]:
            raise HTTPException(
                status_code=400, detail="Confidence must be 'sure' or 'doubt'"
            )

        answer_id = await save_simulation_answer(
            simulation_id=answer.simulation_id,
            question_id=answer.question_id,
            user_answer=answer.user_answer.upper(),
            confidence=answer.confidence,
        )
        return {"id": answer_id, "message": "Resposta salva"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/simulations/{simulation_id}/complete")
async def complete_simulation_endpoint(simulation_id: int):
    try:
        await complete_simulation(simulation_id)
        results = await get_simulation_results(simulation_id)
        suggestions = await calculate_probability_suggestions(simulation_id)
        equilibrium = await get_equilibrium_analysis(simulation_id)
        return {
            "results": results,
            "probability_suggestions": suggestions,
            "equilibrium_analysis": equilibrium,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/simulations/{simulation_id}/results")
async def get_simulation_results_endpoint(simulation_id: int):
    try:
        results = await get_simulation_results(simulation_id)
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/simulations/{simulation_id}/probability")
async def get_probability_suggestions_endpoint(simulation_id: int):
    try:
        suggestions = await calculate_probability_suggestions(simulation_id)
        return suggestions
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/simulations/{simulation_id}/equilibrium")
async def get_equilibrium_endpoint(simulation_id: int):
    try:
        equilibrium = await get_equilibrium_analysis(simulation_id)
        return equilibrium
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
