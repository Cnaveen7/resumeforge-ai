# ResumeForge AI - Coding Standards

## Engineering Philosophy

ResumeForge AI is a production-grade AI application.

We are NOT building:

* tutorial code
* bootcamp code
* prototype code
* hackathon code

We ARE building:

* production code
* maintainable code
* scalable code
* testable code
* observable code

---

# Core Principles

Prefer:

* simplicity over cleverness
* readability over brevity
* explicitness over magic
* maintainability over speed
* correctness over convenience
* composition over inheritance

---

# Architecture Principles

We follow:

* SOLID Principles
* Layered Architecture
* Repository Pattern
* Service Layer Pattern
* Dependency Injection
* Separation of Concerns
* Agent-Based Architecture

---

# Single Responsibility Principle

Every class, function, service, repository and agent should have one responsibility.

Example:

GOOD:

```text
ResumeRepository

ResumeService

ResumeAgent

ResumeEvaluationService
```

BAD:

```text
ResumeManager
```

that:

* validates
* stores
* embeds
* calls AI
* logs
* evaluates

---

# Backend Folder Structure

backend/

api/
services/
repositories/
agents/
workflows/
prompts/
models/
schemas/
core/
utils/
tests/

---

# Frontend Folder Structure

frontend/src/

app/
pages/
features/
components/
hooks/
services/
store/
types/
utils/

---

# API Layer Rules

API routes are responsible for:

* request validation
* response validation
* authentication
* authorization

API routes must NEVER:

* contain business logic
* contain SQL
* contain AI logic
* contain agent orchestration

Example:

GOOD:

```python
@router.post("/resume")
async def upload_resume(
    request: ResumeRequest
):
    return await resume_service.upload(request)
```

BAD:

```python
@router.post("/resume")
async def upload_resume():

    pdf = extract_pdf()

    embeddings = generate_embeddings()

    db.save()

    return result
```

---

# Service Layer Rules

Services are responsible for:

* business logic
* transactions
* coordination
* validations

Services must NEVER:

* contain SQL
* contain route logic
* contain UI logic

Example:

```python
class ResumeService:
    async def process_resume():
        ...
```

---

# Repository Layer Rules

Repositories are responsible for:

* database operations
* queries
* persistence

Repositories must NEVER:

* contain business logic
* contain AI logic
* contain orchestration

Example:

```python
class ResumeRepository:
    async def create():
        ...

    async def get():
        ...

    async def update():
        ...
```

---

# Agent Rules

Agents are responsible for:

* reasoning
* tool calling
* structured outputs
* orchestration

Agents must NEVER:

* access UI
* access frontend
* contain SQL
* contain route logic

Example:

```python
class MatchAnalysisAgent:
    async def execute():
        ...
```

---

# LangGraph Rules

Every node must:

* have one responsibility
* receive structured state
* return structured state

Example:

```python
def resume_node(
    state
):
    return updated_state
```

Avoid:

* giant workflows
* giant prompts
* hidden state

---

# Prompt Engineering Rules

Prompts must NEVER:

* be hardcoded inside services
* be hardcoded inside routes
* be hardcoded inside agents

Store prompts in:

```text
backend/prompts/
```

Example:

```text
prompts/

resume_agent.md

jd_agent.md

match_agent.md

cover_letter_agent.md
```

---

# Structured Outputs

Always prefer:

```json
{
    "skills": [],
    "experience": [],
    "match_score": 85
}
```

Never prefer:

```text
The candidate seems to have good experience...
```

---

# Database Rules

Requirements:

* UUID primary keys
* timestamps
* indexes
* foreign keys
* constraints

Use:

```text
created_at

updated_at
```

on every table.

---

# Naming Rules

Use:

## Files

```text
resume_service.py

resume_repository.py

resume_agent.py
```

---

## Classes

```python
ResumeService

ResumeRepository

ResumeAgent
```

---

## Variables

```python
resume_id

match_score

job_description
```

---

## Constants

```python
MAX_RETRIES

DEFAULT_TIMEOUT
```

---

# Function Rules

Functions should:

* do one thing
* be small
* be testable

GOOD:

```python
extract_resume()

calculate_match()

generate_cover_letter()
```

BAD:

```python
process_everything()
```

---

# Error Handling

Always handle:

* validation errors
* database errors
* AI errors
* vector errors
* browser errors
* network errors

Never:

```python
except:
    pass
```

Always:

```python
except Exception as e:
    logger.exception(e)
    raise
```

---

# Logging

Log:

* API calls
* AI calls
* tool calls
* agent executions
* database queries
* browser actions
* failures

Example:

```python
logger.info(
    "Resume uploaded",
    extra={
        "resume_id": resume_id
    }
)
```

---

# Testing Standards

Every feature requires:

## Unit Tests

* services
* repositories
* agents

---

## Integration Tests

* database
* APIs
* vector DB

---

## Workflow Tests

* LangGraph
* branching
* retries

---

## Browser Tests

* Playwright
* PDF generation

---

# AI Evaluation Standards

Evaluate:

* accuracy
* completeness
* relevance
* faithfulness
* ATS score
* coverage

Store evaluations.

Never trust LLM output blindly.

---

# Frontend Standards

Requirements:

* React functional components
* TypeScript strict mode
* Zustand
* TanStack Query

Avoid:

* prop drilling
* giant components
* inline business logic

---

# Performance Standards

Requirements:

* lazy loading
* pagination
* caching
* streaming responses
* async processing

---

# Security Standards

Requirements:

* validate inputs
* sanitize outputs
* store secrets in env
* never commit API keys
* protect file uploads

---

# Git Standards

Branch naming:

```text
feature/resume-agent

feature/match-analysis

feature/cover-letter
```

Commit format:

```text
feat:

fix:

refactor:

test:

docs:
```

---

# Anti Patterns

Never:

✗ giant services

✗ giant agents

✗ giant prompts

✗ business logic in routes

✗ SQL in services

✗ hardcoded prompts

✗ unstructured outputs

✗ hidden state

✗ fake production data

---

# Ultimate Goal

The codebase should look like:

* a startup product
* a production AI system
* a maintainable engineering platform

and not:

* a tutorial project
* a portfolio demo
* a hackathon submission.
