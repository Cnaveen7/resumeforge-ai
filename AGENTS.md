# AGENTS.md

# ResumeForge AI

## Mission

ResumeForge AI is a production-grade AI Resume Tailoring and Interview Preparation platform.

The goal is to reduce the time required to prepare a high-quality job application package from hours to minutes.

---

# Product Vision

Current workflow:

Find Job
↓
Copy Job Description
↓
Open ChatGPT
↓
Paste Resume
↓
Tailor Resume
↓
Open Overleaf
↓
Modify LaTeX
↓
Compile PDF
↓
Generate Cover Letter
↓
Prepare Interview
↓
Apply

ResumeForge AI automates this workflow.

---

# Core Workflow

Job URL / Job Description
↓
Job Analysis Agent
↓
Resume Analysis Agent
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
Human Approval
↓
Export Package

---

# This Project Is NOT

Do NOT build:

* chatbots
* generic RAG systems
* CRUD dashboards
* admin panels
* tutorial projects
* fake portfolio projects
* fake data generators
* resume builders
* ATS checkers

---

# This Project IS

Build:

* Agentic AI
* Multi-Agent Systems
* LangGraph Workflows
* Human-In-The-Loop Systems
* Resume Intelligence
* Browser Automation
* Structured Outputs
* Evaluation Pipelines
* Production Software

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

---

## Backend

* Python 3.9.6
* FastAPI
* SQLAlchemy
* Alembic

---

## AI

* Gemini 2.5
* Gemini Embeddings
* LangGraph

---

## Databases

* PostgreSQL
* Qdrant

---

## Browser Automation

* Playwright

---

## Infrastructure

* Docker
* Docker Compose
* GitHub Actions

---

# Architecture Rules

Follow:

* SOLID
* Layered Architecture
* Repository Pattern
* Service Pattern
* Dependency Injection
* Separation Of Concerns

---

# Layer Responsibilities

## API

Responsible for:

* validation
* authentication
* authorization

Must NOT:

* contain business logic
* contain AI logic
* contain SQL

---

## Services

Responsible for:

* business logic
* orchestration
* transactions

Must NOT:

* contain SQL
* contain UI logic

---

## Repositories

Responsible for:

* persistence
* queries

Must NOT:

* contain business logic

---

## Agents

Responsible for:

* reasoning
* tool calling
* structured outputs
* orchestration

Must NOT:

* access frontend
* contain SQL

---

# Agent Philosophy

Every agent:

✓ has one responsibility

✓ has structured inputs

✓ has structured outputs

✓ supports retries

✓ supports evaluation

✓ supports observability

---

# Agent List

Resume Agent

JD Analysis Agent

Match Analysis Agent

Gap Analysis Agent

Resume Tailoring Agent

Overleaf Agent

Cover Letter Agent

Interview Agent

Preparation Agent

Human Approval Agent

Export Agent

---

# LangGraph Rules

Use LangGraph for:

* state management
* branching
* retries
* human approval
* persistence

Avoid:

* giant workflows
* giant prompts
* hidden state

---

# Frontend Philosophy

The UI should feel like:

* ChatGPT
* Claude
* Cursor
* Linear
* Notion

Avoid:

* admin templates
* bootstrap dashboards
* rainbow colors
* cluttered cards

Theme:

* monochrome
* clean
* professional

---

# AI Rules

Always use:

* structured outputs
* evaluation
* human approval
* retries
* observability

* **Gemini SDK compatibility rule:** Gemini SDK schemas must never contain nested Field metadata (i.e. nested Pydantic models must not be assigned a `Field(description="...")` attribute, as this forces Pydantic to emit `allOf` wrappers which crash the SDK schema compilation process).

Never trust AI output blindly.

---

# Evaluation Rules

Evaluate:

* relevance
* faithfulness
* groundedness
* completeness
* ATS score
* coverage
* usefulness

Store all evaluations.

---

# Browser Automation Rules

Use Playwright for:

* Overleaf automation
* PDF generation
* browser workflows

Do not use browser automation unless required.

---

# Data Rules

Never generate:

* fake jobs
* fake companies
* fake production data
* fake user data

If external systems fail:

* return errors
* explain failures
* allow retries

---

# Development Strategy

Build incrementally.

For every feature:

1. Define problem.
2. Define user story.
3. Define architecture.
4. Define database changes.
5. Define agent changes.
6. Define frontend changes.
7. Define evaluation.
8. Implement.
9. Test.
10. Verify.

---

# Testing Requirements

Every feature requires:

* unit tests
* integration tests
* API tests
* agent tests
* workflow tests

---

# Code Quality

Prefer:

* readability
* maintainability
* simplicity
* explicitness

Avoid:

* clever code
* giant classes
* giant functions
* giant prompts

---

# ResumeForge AI Goal

Input:

* Resume
* Job Description

Output:

* Tailored Resume
* Compiled PDF
* Cover Letter
* Interview Questions
* Preparation Plan
* Export Package

in minutes instead of hours.

---

# Final Rule

Build ResumeForge AI as if:

A startup is shipping this product to paying customers tomorrow.
