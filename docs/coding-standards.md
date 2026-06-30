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

```text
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
```

---

# Frontend Folder Structure

```text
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
```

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

# Workflow Rules

ResumeForge AI currently uses service-based orchestration.

Rules:

* keep workflows explicit
* avoid hidden state
* avoid giant orchestrators
* keep orchestration observable
* persist execution metadata

Future workflow engines (LangGraph, etc.) may be introduced only when justified by production requirements.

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

job_analysis_agent.md

resume_tailoring_agent.md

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

# Google GenAI SDK Compatibility Rules

The Google GenAI SDK currently has schema serialization limitations when used with Pydantic v2.

To prevent runtime failures such as:

```text
AttributeError: 'NoneType' object has no attribute 'upper'
```

all Gemini-facing schemas must follow these rules.

---

## Rule 1 — Separate Gemini SDK Schemas

Always maintain separate schemas for:

* Gemini SDK communication
* Internal application models

Example:

```text
GeminiJobAnalysisSchema
        ↓
Gemini API
        ↓
JobAnalysisResult
```

Never expose internal application models directly to the SDK.

---

## Rule 2 — No Optional Types

Avoid:

```python
Optional[str]
Optional[int]
Optional[list]
```

---

## Rule 3 — No Union Types

Avoid:

```python
Union[str, int]
str | None
```

---

## Rule 4 — No Nullable Defaults

Avoid:

```python
company: str = None
```

Prefer:

```python
company: str
```

---

## Rule 5 — No Nested Field Metadata

Never:

```python
class JobAnalysisResultSchema(BaseModel):
    job_details: JobDetailsSchema = Field(
        description="Job details"
    )
```

Pydantic v2 wraps nested schemas using:

```json
{
    "allOf": [
        {
            "$ref": "#/$defs/JobDetailsSchema"
        }
    ]
}
```

The Google GenAI SDK cannot resolve nested references inside `allOf`.

---

## Rule 6 — Nested Schemas Must Be Plain References

Always:

```python
class JobAnalysisResultSchema(BaseModel):
    job_details: JobDetailsSchema
    match_analysis: MatchAnalysisDetailsSchema
```

---

## Rule 7 — Validate Generated Schema

Every Gemini-facing schema must pass:

```python
schema = Model.model_json_schema()

assert "allOf" not in json.dumps(schema)
```

before deployment.

---

## Rule 8 — Persist AI Execution Metadata

Every agent execution must persist:

* model_used
* prompt_version
* raw_llm_response
* validation_errors
* latency_ms
* retry_count

inside AgentRun.

---

## Rule 9 — Never Trust Structured Output Blindly

Always validate:

* required fields
* null values
* empty arrays
* malformed JSON
* schema compliance

before persistence.

---

## Rule 10 — Model Hierarchy

ResumeForge AI uses:

```text
PRIMARY_MODEL
        ↓
SECONDARY_MODEL
        ↓
FALLBACK_MODEL
```

Current standard:

```env
PRIMARY_MODEL=gemini-3.5-flash

SECONDARY_MODEL=gemini-2.5-flash

FALLBACK_MODEL=gemini-2.5-flash-lite

EMBEDDING_MODEL=text-embedding-004
```

Rules:

1. Always attempt PRIMARY_MODEL first.
2. Retry transient failures on PRIMARY_MODEL.
3. Fall back to SECONDARY_MODEL only after retry exhaustion.
4. Use FALLBACK_MODEL only for recovery.
5. Persist model_used in AgentRun.

---

# AgentRun Standard

Every agent execution must create an AgentRun record.

Required fields:

```json
{
    "agent_name": "",
    "model_used": "",
    "prompt_version": "",
    "raw_llm_response": "",
    "validation_errors": [],
    "latency_ms": 0,
    "retry_count": 0,
    "status": "",
    "created_at": ""
}
```

This enables:

* debugging
* observability
* evaluation
* auditability
* reproducibility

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

feature/job-analysis

feature/resume-tailoring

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

✗ giant repositories

✗ giant workflows

✗ giant database models

✗ business logic in routes

✗ SQL in services

✗ hardcoded prompts

✗ hardcoded model names

✗ unstructured outputs

✗ hidden state

✗ hidden retries

✗ fake production data

✗ silently swallowed exceptions

✗ mixing Gemini schemas with application schemas

✗ trusting LLM outputs blindly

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