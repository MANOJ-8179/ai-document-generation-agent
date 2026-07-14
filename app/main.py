from __future__ import annotations

import re

from fastapi import FastAPI, HTTPException

from app.document_generator import create_document
from app.executor import execute_plan
from app.llm import generate_content, reflect_on_content
from app.models import AgentRequest, AgentResponse
from app.planner import create_plan

app = FastAPI(title="Autonomous AI Agent", version="2.0.0")


def validate_request(request: str) -> str:
    """Validate the incoming request text before planning or generation."""
    cleaned = request.strip()
    if not cleaned:
        raise ValueError("Request must not be empty.")
    if len(cleaned) < 5:
        raise ValueError("Request must be at least 5 characters long.")
    if len(cleaned) > 5000:
        raise ValueError("Request must be no longer than 5000 characters.")
    if not re.search(r"[a-zA-Z]", cleaned):
        raise ValueError("Request must contain some letters.")
    return cleaned


@app.get("/")
def health() -> dict[str, str]:
    return {"message": "Autonomous AI agent is ready. Send a POST request to /agent with a JSON body containing 'request'."}


@app.post("/agent", response_model=AgentResponse)
def run_agent(payload: AgentRequest) -> AgentResponse:
    try:
        request_text = validate_request(payload.request)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    document_type, plan, assumptions = create_plan(request_text)
    execution_summary = execute_plan(plan, request_text, document_type)

    content = generate_content(request_text, document_type, plan)
    refined_content = reflect_on_content(request_text, document_type, content)

    document_path = create_document(request_text, document_type, plan, assumptions, refined_content)

    return AgentResponse(
        message=f"Completed the request and created a polished {document_type.lower()} document.",
        document_path=document_path,
        document_type=document_type,
        plan=plan,
        assumptions=assumptions,
        execution_summary=execution_summary,
    )
