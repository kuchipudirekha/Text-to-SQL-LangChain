# Text-to-SQL Generator

## Overview
An LLM application that turns a plain-English question and a database schema into a SQL query with an explanation.

**Live demo:** https://text-to-sql-langchain.onrender.com

## Problem Statement
Business users know what data they need but can't write SQL, so they depend on technical teams even for simple reports.

## Objectives
- Generate SQL using only the schema provided
- Return structured output: `sql_query`, `explanation`, `tables_used`, `conditions_applied`
- Flag missing or unclear details instead of guessing
- Refuse unsafe or off-topic requests

## Workflow
```mermaid
flowchart TD
    A[Schema + question] --> B[Input guardrails]
    B --> C{Redis cache hit?}
    C -- Yes --> H[Output guardrails]
    C -- No --> D[Parallel analysis: schema, ambiguity, safety]
    D --> E{Router}
    E --> F[Refuse / clarify / report missing / generate SQL]
    F --> G[Query record saved to cache]
    G --> H
    H --> I[Read-only execution and results]
```
A request blocked by the input guardrails stops immediately.

## Technologies
Python, LangChain, Gemini, Pydantic, SQLite, Gradio, Langfuse, Redis Cloud, Render

## Installation
```
pip install -r requirements.txt
python create_db.py
python gradio_app.py
```
Create a `.env` file with `GOOGLE_API_KEY`, `LANGFUSE_SECRET_KEY`, `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_BASE_URL` and `REDIS_URL`.

## Key Features
- `RunnableParallel` for three independent checks
- `RunnableBranch` for conditional routing
- `PydanticOutputParser` for structured output
- Guardrails: input checks, SELECT-only validation, read-only database
- Redis caching of model results for 1 hour
- Langfuse tracing of model calls, time and token usage

## Evaluation
Eight synthetic test cases (`evaluate.py`). First run: 7/8 accurate, 8/8 consistent.

## Observed Issues
- "Show students' phone numbers" was inconsistent once. Four further runs matched the expected status.
- "Students in Datascience" was flagged as missing information until the CLASS values were added to the schema.
- "Show recent students" was wrongly refused until the safety prompt was clarified.

## Limitations
- Queries run only on the sample STUDENT table.
- The same model grades its own explanations, so those scores are limited evidence.