from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.graph.workflow import copilot_graph
from app.models.schemas import StartRunRequestDto, RunResponseDto

router = APIRouter(prefix="/runs", tags=["runs"])

@router.post("", response_model=RunResponseDto)
async def start_run(body: StartRunRequestDto):
    initial_state = {
        "ticket_id": str(body.ticket_id),
        "evidence": [],
        "messaged": [],
    }

    try:
        final_state = await copilot_graph.ainvoke(initial_state)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    if final_state.get("error"):
        raise HTTPException(status_code=400, detail=final_state["error"])

    return RunResponseDto(
        ticket_id=final_state.get("ticket_id"),
        classification=final_state.get("classification"),
        evidence=final_state.get("evidence"),
        draft=final_state.get("draft"),
        check=final_state.get("check"),
    )