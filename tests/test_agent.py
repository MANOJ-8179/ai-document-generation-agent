import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from docx import Document

from app.document_generator import build_document_sections, create_document
from app.main import validate_request
from app.planner import create_plan, infer_document_type


class AgentPlanningTests(unittest.TestCase):
    def test_infer_document_type_for_proposal(self) -> None:
        doc_type = infer_document_type("Create a proposal for an AI hospital system")
        self.assertEqual(doc_type, "Business Proposal")

    def test_create_plan_returns_document_type_plan_and_assumptions(self) -> None:
        doc_type, plan, assumptions = create_plan("Create a proposal for an AI hospital system")
        self.assertEqual(doc_type, "Business Proposal")
        self.assertGreaterEqual(len(plan), 4)
        self.assertTrue(any("write" in step.lower() or "draft" in step.lower() for step in plan))
        self.assertTrue(assumptions)

    def test_create_plan_for_meeting_minutes(self) -> None:
        doc_type, plan, assumptions = create_plan("Draft meeting minutes for our Q3 planning session")
        self.assertEqual(doc_type, "Meeting Minutes")
        self.assertGreaterEqual(len(plan), 4)

    def test_document_sections_match_document_type(self) -> None:
        sections = build_document_sections("Meeting Minutes")
        self.assertIn("Meeting Overview", sections)
        self.assertIn("Action Items", sections)

    def test_validate_request_rejects_blank_input(self) -> None:
        with self.assertRaises(ValueError):
            validate_request("   ")

    def test_create_plan_captures_missing_budget_and_team_size(self) -> None:
        doc_type, plan, assumptions = create_plan(
            "Draft a proposal for a clinic, but the budget and team size are unclear, so make reasonable assumptions"
        )
        self.assertEqual(doc_type, "Business Proposal")
        self.assertGreaterEqual(len(plan), 4)
        self.assertTrue(any("budget" in assumption.lower() or "team size" in assumption.lower() for assumption in assumptions))

    def test_create_document_uses_configured_output_directory(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch.dict(os.environ, {"OUTPUT_DIR": temp_dir}, clear=False):
                output_path = create_document(
                    "Create a short report",
                    "Business Report",
                    ["Draft the report"],
                    ["Assume a concise structure"],
                    "A concise report body.",
                )
            self.assertTrue(Path(output_path).parent == Path(temp_dir))
            self.assertTrue(Path(output_path).exists())

    def test_create_document_includes_request_context_in_sections(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch.dict(os.environ, {"OUTPUT_DIR": temp_dir}, clear=False):
                output_path = create_document(
                    "Create a short report for a clinic",
                    "Business Report",
                    ["Draft the report"],
                    ["Assume a concise structure"],
                    "A concise report body.",
                )

            document = Document(output_path)
            text = "\n".join(paragraph.text for paragraph in document.paragraphs)
            self.assertIn("short report", text.lower())
            self.assertIn("clinic", text.lower())


if __name__ == "__main__":
    unittest.main()

