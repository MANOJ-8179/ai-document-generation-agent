# AI Document Generation Agent

An autonomous AI agent built with FastAPI and Python that turns natural language requests into professionally structured Microsoft Word documents.

## Overview

This project accepts a plain-English request, creates a lightweight execution plan, generates document content, and exports a polished `.docx` file. It is designed as a portfolio-friendly AI agent example with planning, validation, and document generation in one workflow.

## Features

- FastAPI REST API with a `/agent` endpoint
- Natural-language request handling
- Input validation and guardrails
- Multi-step planning logic
- Automated Word document generation with `python-docx`
- Optional Ollama integration when `USE_OLLAMA=true`
- Unit tests for planning and document generation

## Tech Stack

- Python
- FastAPI
- Uvicorn
- python-docx
- Ollama
- unittest

## Installation

```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run locally

```bash
uvicorn app.main:app --reload
```

Then open:

- http://127.0.0.1:8000/ for the health check
- http://127.0.0.1:8000/docs for Swagger UI

## Example API Request

```bash
curl -X POST http://127.0.0.1:8000/agent -H "Content-Type: application/json" -d '{"request":"Create a project proposal for an AI assistant for a small consulting firm."}'
```

## Configuration

- Set `OUTPUT_DIR` to change the folder where generated `.docx` files are written.
- The API rejects empty or very short requests before planning begins.

## Project Structure

```text
Assisment/
├── app/
│   ├── document_generator.py
│   ├── executor.py
│   ├── llm.py
│   ├── main.py
│   ├── models.py
│   └── planner.py
├── tests/
├── generated_documents/
├── screenshots/
├── README.md
├── requirements.txt
├── .gitignore
└── LICENSE
```

## Screenshots

Add screenshots of the Swagger UI, the running server, and the generated Word document to the `screenshots/` folder before publishing to GitHub.

## Two demonstration requests
- Standard request: "Create a business proposal for a new AI assistant service for a small accounting firm."
- Complex request: "Draft a project plan for launching an AI copilot for a retail company, but the budget and team size are unclear, so make reasonable assumptions and explain them."
