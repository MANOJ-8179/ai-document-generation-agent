from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional, Tuple
from urllib import error, request as urllib_request


def _infer_document_type_keyword(request: str) -> str:
    """Fallback keyword-based document type inference."""
    lowered = request.lower()
    if any(word in lowered for word in ["meeting", "minutes", "agenda"]):
        return "Meeting Minutes"
    if any(word in lowered for word in ["proposal", "business case", "pitch"]):
        return "Business Proposal"
    if any(word in lowered for word in ["project plan", "roadmap", "timeline"]):
        return "Project Plan"
    if any(word in lowered for word in ["sop", "standard operating procedure"]):
        return "Standard Operating Procedure"
    if any(word in lowered for word in ["technical design", "architecture", "system design"]):
        return "Technical Design"
    if any(word in lowered for word in ["report", "summary", "update"]):
        return "Business Report"
    return "Business Report"


def _call_ollama_for_plan(request: str) -> Optional[Dict[str, Any]]:
    """Call Ollama to generate a structured plan as JSON."""
    if os.getenv("USE_OLLAMA", "false").lower() != "true":
        return None

    prompt = (
        f"You are an autonomous agent. Given this user request, generate a structured JSON plan.\n\n"
        f"Request: {request}\n\n"
        f"Return ONLY valid JSON (no markdown, no extra text) with this exact structure:\n"
        f'{{"document_type": "Business Proposal", "plan": ["step1", "step2", ...], "assumptions": ["assumption1", ...]}}\n\n'
        f"document_type should be one of: Meeting Minutes, Business Proposal, Project Plan, Technical Design, Standard Operating Procedure, Business Report.\n"
        f"plan should have 5 concrete steps.\n"
        f"assumptions should list any assumptions made about missing information."
    )

    try:
        payload = {
            "model": os.getenv("OLLAMA_MODEL", "llama3.2"),
            "prompt": prompt,
            "stream": False,
        }
        data = json.dumps(payload).encode("utf-8")
        req = urllib_request.Request(
            f"{os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')}/api/generate",
            data=data,
            headers={"Content-Type": "application/json"},
        )
        with urllib_request.urlopen(req, timeout=8) as response:
            body = json.load(response)
            text = body.get("response", "").strip()
            plan_json = json.loads(text)
            if isinstance(plan_json, dict) and "document_type" in plan_json and "plan" in plan_json:
                return plan_json
    except (error.URLError, error.HTTPError, TimeoutError, json.JSONDecodeError):
        pass
    return None


def _fallback_plan(document_type: str, request: str) -> Dict[str, Any]:
    """Fallback static plan when LLM is unavailable."""
    assumptions: List[str] = []
    lowered = request.lower()
    if any(term in lowered for term in ["unclear", "ambiguous", "complex", "assume", "reasonable assumptions", "multi-step"]):
        assumptions.append("The agent made reasonable assumptions to keep the document practical and complete.")
    if any(term in lowered for term in ["budget", "team size", "team-size", "team size is unclear", "budget is unclear"]):
        assumptions.append("The plan assumes missing budget and team size details are filled in with reasonable estimates.")

    if document_type == "Meeting Minutes":
        plan = [
            "Understand the meeting goal and audience",
            "Capture the meeting title, attendees, and purpose",
            "Summarize the key discussion topics",
            "List action items and responsibilities",
            "Draft meeting minutes and review for completeness",
        ]
        assumptions.append("The minutes use a concise business style with action items and follow-up details.")
    elif document_type == "Business Proposal":
        plan = [
            "Understand the client need and desired outcome",
            "Define the problem statement and proposed solution",
            "Draft the proposal sections and business value",
            "Write the implementation approach and expected benefits",
            "Review the proposal and finalize the document",
        ]
        assumptions.append("The proposal emphasizes value, clarity, and a practical implementation approach.")
    elif document_type == "Project Plan":
        plan = [
            "Clarify the project goals and constraints",
            "Define major milestones and deliverables",
            "Estimate the timeline and success metrics",
            "Document risks and mitigation actions",
            "Review the plan and prepare the final document",
        ]
        assumptions.append("The plan includes a simple milestone-based structure with clear delivery points.")
    elif document_type == "Technical Design":
        plan = [
            "Understand the system context and requirements",
            "Outline the architecture and main components",
            "Describe data flow and integration points",
            "Capture risks, constraints, and security considerations",
            "Review the design and produce the final document",
        ]
        assumptions.append("The design uses a straightforward architecture summary with risks and considerations.")
    else:
        plan = [
            "Understand the request and expected audience",
            "Structure the report around the core objective",
            "Draft the main findings and recommended next steps",
            "Review and refine the report for clarity",
        ]
        assumptions.append("The report uses a standard business format with executive guidance.")

    return {
        "document_type": document_type,
        "plan": plan,
        "assumptions": assumptions,
    }


def create_plan(request: str) -> Tuple[str, List[str], List[str]]:
    """Create an execution plan using LLM, with fallback to keyword-based inference."""
    llm_plan = _call_ollama_for_plan(request)
    
    if llm_plan:
        document_type = llm_plan.get("document_type", _infer_document_type_keyword(request))
        plan = llm_plan.get("plan", [])
        assumptions = llm_plan.get("assumptions", [])
        
        if isinstance(plan, list) and len(plan) >= 4:
            return document_type, plan[:5], assumptions
    
    document_type = _infer_document_type_keyword(request)
    fallback = _fallback_plan(document_type, request)
    return fallback["document_type"], fallback["plan"], fallback["assumptions"]


def infer_document_type(request: str) -> str:
    """Infer document type from request."""
    return _infer_document_type_keyword(request)
