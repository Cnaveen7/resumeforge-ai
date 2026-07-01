# ResumeForge AI - Architecture

## Engineering Philosophy

ResumeForge AI is a production-grade AI application.

This project is NOT:

* a tutorial project
* a CRUD application
* a chatbot
* a demo project

This project IS:

* a full-stack AI product
* an AI workflow system
* a human-in-the-loop application
* a production-grade engineering project

---

# Technology Stack

## Frontend

* React
* TypeScript
* Vite
* TailwindCSS
* shadcn/ui
* Zustand
* TanStack Query
* React Router

---

## Backend

* Python 3.9.6
* FastAPI
* Pydantic v2
* SQLAlchemy
* Alembic

---

## AI Stack

```env
PRIMARY_MODEL=gemini-3.5-flash
SECONDARY_MODEL=gemini-2.5-flash
FALLBACK_MODEL=gemini-2.5-flash-lite

EMBEDDING_MODEL=text-embedding-004
```

Current AI SDK:

* google-genai SDK

---

## Databases

### Relational Database

* PostgreSQL

Stores:

* users
* resumes
* jobs
* match_analyses
* evaluations
* agent_runs
* future resume_versions
* future cover_letters
* future interviews

---

### Vector Database

* Qdrant

Stores:

* resume embeddings
* resume chunks
* semantic metadata
* future job embeddings

---

## Browser Automation

Future:

* Playwright

Responsibilities:

* open Overleaf
* modify LaTeX
* compile PDFs
* download artifacts

---

## Infrastructure

* Docker
* Docker Compose
* GitHub Actions
* AWS EC2

---

# Architectural Principles

We follow:

* SOLID Principles
* Layered Architecture
* Repository Pattern
* Service Layer Pattern
* Dependency Injection
* Separation of Concerns
* Agent-Based Architecture

---

# High-Level Architecture

```text
                    Frontend
                        ↓
                    API Layer
                        ↓
                  Service Layer
                        ↓
                  Agent Layer
                        ↓
               Repository Layer
                        ↓
                  Database Layer
```

---

# Current PRP Architecture

```text
Resume Upload
        ↓
Resume Service
        ↓
Resume Agent
        ↓
Evaluation Service
        ↓
PostgreSQL
        ↓
Qdrant


Job Description
        ↓
Job Service
        ↓
Job Analysis Agent
        ↓
Evaluation Service
        ↓
PostgreSQL
```

---

# Backend Folder Structure

```text
backend/

api/
services/
repositories/
agents/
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

# Layer Responsibilities

---

## API Layer

Responsibilities:

* request validation
* response validation
* authentication
* authorization

Must NEVER:

* contain business logic
* contain AI logic
* contain SQL

Example:

```text
POST /api/v1/resumes/upload

POST /api/v1/jobs/analyze
```

---

## Service Layer

Responsibilities:

* business logic
* orchestration
* validation
* transactions
* evaluation triggering

Must NEVER:

* contain SQL
* contain route logic
* contain frontend logic

Current services:

```text
ResumeService

JobService

EvaluationService
```

---

## Repository Layer

Responsibilities:

* CRUD
* persistence
* database queries

Must NEVER:

* contain business logic
* contain AI logic

Current repositories:

```text
UserRepository

ResumeRepository

JobRepository

MatchAnalysisRepository

AgentRunRepository

EvaluationRepository
```

---

## Agent Layer

Responsibilities:

* AI reasoning
* structured outputs
* retries
* failover
* validation

Must NEVER:

* access frontend
* contain SQL
* contain API routes

Current agents:

```text
ResumeAgent

JobAnalysisAgent
```

Future agents:

```text
MatchAnalysisAgent

GapAnalysisAgent

ResumeTailoringAgent

CoverLetterAgent

InterviewAgent

PreparationAgent

OverleafAgent
```

---

# PRP1 Architecture

## Resume Intelligence Engine

Input:

```text
Resume File
```

Processing:

```text
Upload
    ↓
Extraction
    ↓
Resume Agent
    ↓
Evaluation
    ↓
Embeddings
    ↓
Persistence
```

Output:

```text
Resume Profile
+
Embeddings
+
Evaluation Metrics
```

---

# PRP2 Architecture

## Job Intelligence Engine

Input:

```text
Job URL
or
Job Description
```

Processing:

```text
Job Service
        ↓
Job Analysis Agent
        ↓
Match Analysis
        ↓
Evaluation Service
        ↓
Persistence
```

Output:

```text
Match Score
Matched Skills
Missing Skills
Strengths
Weaknesses
Recommendations
Evaluations
```

---

# PRP3 Architecture

## Resume Tailoring Engine

Input:

```text
Resume Profile
+
Job Analysis
+
Match Analysis
```

Processing:

```text
Resume Tailoring Agent
            ↓
ATS Optimization
            ↓
Resume Evaluation
            ↓
Resume Versioning
            ↓
LaTeX Generation
            ↓
PDF Generation
```

Output:

```text
Tailored Resume
+
ATS Score
+
Improved Match Score
+
PDF
```

---

# AI Architecture

ResumeForge uses:

```text
PRIMARY_MODEL
        ↓
SECONDARY_MODEL
        ↓
FALLBACK_MODEL
```

Example:

```text
gemini-3.5-flash
        ↓
gemini-2.5-flash
        ↓
gemini-2.5-flash-lite
```

Rules:

* always try PRIMARY first
* retry PRIMARY
* fail over to SECONDARY
* use FALLBACK only for recovery
* persist model_used

---

# Gemini Schema Architecture

Separate schemas into:

```text
Gemini SDK Schemas
            ↓
Validation Layer
            ↓
Application Schemas
```

Example:

```text
GeminiJobAnalysisSchema
                ↓
Gemini API
                ↓
Validation
                ↓
JobAnalysisResult
```

Rules:

* no Optional fields
* no Union fields
* no nullable defaults
* no nested Field metadata
* no allOf schema wrappers

---

# AgentRun Architecture

Every AI execution creates:

```json
{
    "agent_name": "",
    "model_used": "",
    "prompt_version": "",
    "raw_llm_response": "",
    "validation_errors": [],
    "latency_ms": 0,
    "retry_count": 0,
    "status": ""
}
```

Purpose:

* observability
* debugging
* evaluation
* auditability
* reproducibility

---

# Evaluation Architecture

```text
AI Agent
      ↓
Generated Output
      ↓
Evaluation Service
      ↓
Evaluation Metrics
      ↓
Database
```

Current evaluations:

* Resume Extraction
* Job Analysis
* Match Analysis

Future evaluations:

* Resume Tailoring
* Cover Letter
* Interview Questions
* Preparation Plans

---

# Database Architecture

Current Tables:

```text
users

resumes

jobs

match_analyses

agent_runs

evaluations
```

Future Tables:

```text
resume_versions

cover_letters

interviews

preparation_plans

exports
```

---

# Security Architecture

Requirements:

* validate inputs
* sanitize outputs
* environment secrets
* API key isolation
* file validation
* upload restrictions

Never:

* commit API keys
* trust LLM outputs
* trust uploaded files

---

# Observability Architecture

Track:

* agent execution time
* retries
* failures
* model selection
* evaluation scores
* token usage
* validation errors

Store:

```text
AgentRun
Evaluation
```

---

# Future Architecture

Future additions:

* LangGraph workflows
* Human approval workflows
* Browser automation
* Overleaf integration
* Multi-agent orchestration
* Long-term memory
* MCP integration

---

# Ultimate Goal

```text
Resume
        +
Job Description
                ↓
Resume Intelligence
                ↓
Job Intelligence
                ↓
Resume Tailoring
                ↓
PDF Generation
                ↓
Cover Letter
                ↓
Interview Preparation
                ↓
Human Approval
                ↓
Export Package
```

while maintaining:

* correctness
* observability
* evaluation
* scalability
* maintainability
* production readiness