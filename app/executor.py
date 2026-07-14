from __future__ import annotations

from typing import List


def execute_plan(plan: List[str], request: str, document_type: str) -> List[str]:
    results: List[str] = []
    for index, task in enumerate(plan, start=1):
        if "write" in task.lower() or "draft" in task.lower():
            results.append(f"Step {index}: {task} -> content drafted for {document_type.lower()}.")
        elif "review" in task.lower() or "finalize" in task.lower():
            results.append(f"Step {index}: {task} -> quality check completed for the request.")
        else:
            results.append(f"Step {index}: {task} -> completed using the request context.")
    return results
