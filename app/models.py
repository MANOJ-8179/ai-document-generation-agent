from typing import List

from pydantic import BaseModel, Field


class AgentRequest(BaseModel):
    request: str = Field(..., min_length=5, max_length=5000)


class AgentResponse(BaseModel):
    message: str
    document_path: str
    document_type: str
    plan: List[str]
    assumptions: List[str]
    execution_summary: List[str]
