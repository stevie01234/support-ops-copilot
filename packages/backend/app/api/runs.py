from uuid import uuid4
from fastapi import APIRouter, HTTPException, Request
from langgraph.types import Command

from app.models.schemas import (
    StartRunRequestDto, StartRunResponseDto, ReviewRequestDto, ReviewResponseDto
)

router = APIRouter(prefix="/runs", tags=["runs"])

@router.post("", response_model=StartRunResponseDto)
async def start_run(body: StartRunRequestDto, request: Request):
    graph = request.app.state.copilot_graph
    run_id = str(uuid4())
    config = {"configurable": {"thread_id": run_id}}

    initial_state = {
        "ticket_id": str(body.ticket_id),
        "evidence": [],
        "messages": [],
        "status": "running",
    }

    await graph.ainvoke(initial_state, config=config)

    # Read state from snapshot
    snapshot = await graph.aget_state(config)
    values = snapshot.values

    return StartRunResponseDto(
        run_id=run_id,
        status="waiting_review",
        classification=values.get("classification"),
        evidence=values.get("evidence", []),
        draft=values.get("draft"),
        check=values.get("check"),
    )


@router.post("/{run_id}/review", response_model=ReviewResponseDto)
async def submit_review(run_id: str, body: ReviewRequestDto, request: Request):
    graph = request.app.state.copilot_graph
    config = {"configurable": {"thread_id": run_id}}

    decision = {
        "action": body.action,
        "edited_body": body.edited_body,
        "note": body.note,
    }

    await graph.ainvoke(Command(resume=decision), config=config)
    snapshot = await graph.aget_state(config)
    values = snapshot.values

    status = values.get("status")
    if body.action == "reject":
        status = "rejected"
    elif not status:
        status = "completed"

    return ReviewResponseDto(
        run_id=run_id,
        status=status,
        final_reply=values.get("final_reply"),
    )