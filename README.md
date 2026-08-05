# ADF JSON to PySpark Generator POC

## Project Overview

This project is a backend-focused Proof of Concept that converts a small Azure Data Factory pipeline JSON into equivalent PySpark code.

It supports only:

- Copy Activity
- Lookup Activity
- Set Variable
- If Condition

The system is intentionally modular so that rule-based logic can later be replaced or enhanced with Azure OpenAI or another LLM.

## Key Features

- Upload ADF pipeline JSON
- Parse and validate pipeline structure
- Analyze pipeline activities and business flow
- Generate rule-based PySpark code
- Produce migration documentation
- Download generated Python file
- Run unit tests

## Folder Structure

backend/
app/
api/
agents/
parser/
generator/
services/
models/
schemas/
prompts/
utils/
sample_json/
generated/
tests/

## Tech Stack

- Python 3.12
- FastAPI
- Pydantic
- Uvicorn
- LangGraph
- LangChain-compatible architecture

## Supported Activities

- Copy
- Lookup
- Set Variable
- If Condition

## Unsupported Activities

Examples:
- ForEach
- ExecutePipeline
- DataFlow
- Web
- Notebook
- Custom
- Delete
- StoredProcedure

Unsupported items are ignored in code generation and reported in documentation.

## Installation

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt