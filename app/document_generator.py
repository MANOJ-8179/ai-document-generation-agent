from __future__ import annotations

import os
import re
import uuid
from datetime import datetime
from pathlib import Path
from typing import List

from docx import Document
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx.shared import Pt


def build_document_sections(document_type: str) -> List[str]:
    if document_type == "Meeting Minutes":
        return ["Meeting Overview", "Attendees", "Discussion Points", "Action Items", "Next Steps"]
    if document_type == "Business Proposal":
        return ["Problem Statement", "Proposed Solution", "Business Value", "Implementation Plan", "Risks and Mitigations"]
    if document_type == "Project Plan":
        return ["Goals and Objectives", "Milestones", "Timeline", "Deliverables", "Risk Management"]
    if document_type == "Technical Design":
        return ["Architecture Overview", "Core Components", "Data Flow", "Security Considerations", "Risks"]
    if document_type == "Standard Operating Procedure":
        return ["Purpose", "Scope", "Procedure", "Responsibilities", "Review Cycle"]
    return ["Executive Summary", "Context", "Approach", "Expected Outcome", "Next Steps"]


def create_document(request: str, document_type: str, plan: List[str], assumptions: List[str], content: str) -> str:
    output_dir = Path(os.getenv("OUTPUT_DIR", "generated_documents")).expanduser()
    output_dir.mkdir(parents=True, exist_ok=True)

    slug = re.sub(r"[^a-z0-9]+", "-", request.lower()).strip("-")[:40] or "generated-document"
    filename = f"{slug}-{uuid.uuid4().hex[:6]}.docx"
    output_path = output_dir / filename

    document = Document()
    document.styles["Normal"].font.name = "Calibri"
    document.styles["Normal"].font.size = Pt(11)

    title = document.add_heading(document_type, 1)
    title.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    document.add_paragraph(f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    document.add_paragraph()

    sections = build_document_sections(document_type)
    document.add_heading(sections[0], level=2)
    document.add_paragraph(content)

    for heading in sections[1:]:
        document.add_heading(heading, level=2)
        section_body = (
            f"This section addresses the {heading.lower()} for the request '{request}'. "
            f"It translates the documented intent into a practical, business-ready summary that supports the planned execution path."
        )
        document.add_paragraph(section_body)

    document.add_heading("Execution Plan", level=2)
    for item in plan:
        document.add_paragraph(item, style="List Bullet")

    if assumptions:
        document.add_heading("Assumptions", level=2)
        for assumption in assumptions:
            document.add_paragraph(assumption, style="List Bullet")

    document.save(output_path)
    return str(output_path)
