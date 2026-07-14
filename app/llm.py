from __future__ import annotations

import json
import os
from typing import Optional
from urllib import error, request


def generate_content(request: str, document_type: str, plan: list[str]) -> str:
    prompt = (
        f"Write a polished {document_type.lower()} based on this request: {request}. "
        f"Use a professional business tone and include a short introduction, key points, and practical next steps. "
        f"The execution plan is: {'; '.join(plan)}"
    )
    llm_text = _call_ollama(prompt)
    if llm_text:
        return llm_text
    return (
        f"This {document_type.lower()} was generated from the request '{request}'. "
        f"It includes an executive overview, the planned actions, and a concise final recommendation."
    )


def reflect_on_content(request: str, document_type: str, content: str) -> str:
    prompt = (
        f"Review and improve this {document_type.lower()} content for clarity and completeness. "
        f"Keep the tone professional and concise.\n\nContent:\n{content}"
    )
    llm_text = _call_ollama(prompt)
    if llm_text:
        return llm_text
    return content


def _call_ollama(prompt: str) -> Optional[str]:
    if os.getenv("USE_OLLAMA", "false").lower() != "true":
        return None
    try:
        payload = {
            "model": os.getenv("OLLAMA_MODEL", "llama3.2"),
            "prompt": prompt,
            "stream": False,
        }
        data = json.dumps(payload).encode("utf-8")
        req = request.Request(
            f"{os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')}/api/generate",
            data=data,
            headers={"Content-Type": "application/json"},
        )
        with request.urlopen(req, timeout=6) as response:
            body = json.load(response)
            return body.get("response", "").strip() or None
    except (error.URLError, error.HTTPError, TimeoutError, json.JSONDecodeError):
        return None
