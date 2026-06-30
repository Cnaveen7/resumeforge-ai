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
* an agentic workflow system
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
* Pydantic
* SQLAlchemy
* Alembic

---

## AI Stack

* Gemini 3.5 / 2.5
* Gemini Embeddings
* LangGraph

---

## Databases

### Relational Database

* PostgreSQL

Stores:

* users
* resumes
* job descriptions
* resume versions
* match analysis
* cover letters
* interview questions
* preparation plans
* exports
* agent executions

---

### Vector Database

* Qdrant

Stores:

* resume chunks
* job description embeddings
* semantic metadata

---

## Browser Automation

* Playwright

Responsibilities:

* open Overleaf
* modify LaTeX files
* compile PDFs
* download PDFs

---

## Infrastructure

* Docker
* Docker Compose
* GitHub Actions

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

# Layered Architecture

Frontend
↓
API Layer
↓
Service Layer
↓
Repository Layer
↓
Database Layer

AI Workflow:

Frontend
↓
API
↓
LangGraph
↓
AI Agents
↓
Tools
↓
Databases

---

# Backend Architecture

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

---

# Frontend Architecture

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

# Rules

## API Layer

Responsibilities:

* validate requests
* validate responses
* authentication
* authorization

Must NOT:

* contain business logic
* contain AI logic
* access databases directly

---

## Service Layer

Responsibilities:

* business logic
* workflow coordination
* transaction handling

Must NOT:

* contain SQL
* contain route logic

---

## Repository Layer

Responsibilities:

* database access
* CRUD operations
* query optimization

Must NOT:

* contain business logic

---

## Agent Layer

Responsibilities:

* AI reasoning
* tool calling
* structured outputs
* orchestration

Must NOT:

* directly access frontend
* directly manipulate UI

---

# Agent Architecture

Resume Agent
↓
JD Analysis Agent
↓
Match Analysis Agent
↓
Gap Analysis Agent
↓
Resume Tailoring Agent
↓
Overleaf Agent
↓
Cover Letter Agent
↓
Interview Agent
↓
Preparation Agent
↓
Human Approval Agent

---

# LangGraph Architecture

START
↓
Resume Analysis
↓
Job Analysis
↓
Match Analysis
↓
Gap Analysis
↓
Resume Tailoring
↓
Overleaf Workflow
↓
Cover Letter
↓
Interview Questions
↓
Preparation Plan
↓
Human Approval
↓
Export
↓
END

---

# AI Design Principles

Use:

* Structured Outputs
* Tool Calling
* Agent Orchestration
* Memory
* Evaluation
* Human-in-the-loop workflows

Avoid:

* free-form AI responses
* prompt spaghetti
* hardcoded prompts
* agent coupling

---

# Error Handling

Every layer must handle:

* validation failures
* database failures
* AI failures
* vector search failures
* browser automation failures
* external API failures

Errors must:

* be logged
* be recoverable
* provide user-friendly messages

---

# Logging

Log:

* API requests
* AI calls
* tool calls
* agent executions
* browser actions
* database transactions
* failures
* performance metrics

---

# Testing Strategy

Implement:

* unit tests
* integration tests
* API tests
* agent tests
* browser automation tests
* end-to-end tests

---

# Development Strategy

Build incrementally.

Never build the entire application at once.

For every feature:

1. Define requirements.
2. Define architecture.
3. Define API.
4. Define database schema.
5. Define agent workflow.
6. Define frontend components.
7. Implement.
8. Test.
9. Verify.

---

# Non Functional Requirements

Requirements:

* maintainability
* scalability
* observability
* extensibility
* reliability
* testability
* production readiness

---

# Ultimate Goal

The objective of ResumeForge AI is:

Job Description
↓
Resume Analysis
↓
Resume Tailoring
↓
LaTeX Modification
↓
PDF Compilation
↓
Cover Letter Generation
↓
Interview Preparation
↓
Human Approval
↓
Export Package

in minutes instead of hours.