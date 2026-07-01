# ResumeForge AI

## Tagline

AI Resume Tailoring & Interview Preparation Platform

---

# Problem Statement

Job seekers spend a significant amount of time manually tailoring resumes and preparing for interviews.

The current workflow is repetitive and inefficient:

```text
Find Job
↓
Open Job Description
↓
Copy Job Description
↓
Open ChatGPT/Gemini
↓
Paste Resume
↓
Ask AI to Tailor Resume
↓
Open Overleaf
↓
Modify LaTeX Resume
↓
Compile PDF
↓
Download PDF
↓
Generate Cover Letter
↓
Prepare Interview Questions
↓
Create Study Plan
↓
Apply
```

This process is:

* repetitive
* time consuming
* inconsistent
* difficult to scale
* mentally exhausting

---

# Product Vision

ResumeForge AI automates the entire resume tailoring and interview preparation workflow.

The user provides:

* Resume
* Job URL or Job Description

The AI system automatically:

* analyzes the resume
* analyzes the job description
* calculates match scores
* identifies skill gaps
* tailors the resume
* optimizes ATS compatibility
* generates LaTeX resumes
* compiles PDFs
* generates cover letters
* generates interview questions
* generates preparation plans
* asks for human approval
* exports the final application package

---

# Product Workflow

```text
Resume Upload
        +
Job URL / Job Description
                ↓
Resume Intelligence
                ↓
Job Intelligence
                ↓
Match Analysis
                ↓
Gap Analysis
                ↓
Resume Tailoring
                ↓
Resume Evaluation
                ↓
LaTeX Generation
                ↓
PDF Generation
                ↓
Cover Letter
                ↓
Interview Preparation
                ↓
Preparation Plan
                ↓
Human Approval
                ↓
Export Package
```

---

# Target Users

* Software Engineers
* Frontend Engineers
* Backend Engineers
* Full Stack Engineers
* AI Engineers
* GenAI Engineers
* Students
* Job Seekers

---

# Goals

The goals of ResumeForge AI are:

* Reduce resume tailoring time from hours to minutes.
* Increase ATS compatibility.
* Improve interview preparation.
* Improve application quality.
* Automate repetitive workflows.
* Keep humans in control.
* Preserve factual correctness.
* Build a production-grade AI application workflow.

---

# Non Goals

ResumeForge AI is NOT:

* a chatbot
* a generic RAG application
* a PDF question-answering system
* a resume builder
* a LinkedIn scraper
* an autonomous job application bot
* a fake portfolio project

---

# Key Differentiators

ResumeForge AI combines:

* Resume Intelligence
* Job Intelligence
* Resume Tailoring
* ATS Optimization
* Agentic AI
* Human Approval
* Structured Outputs
* AI Evaluation
* Browser Automation
* Production-grade Architecture

into a single workflow.

---

# Product Roadmap

---

## PRP1 — Resume Intelligence Engine ✅

### Objective

Understand the candidate.

### Features

* Resume upload
* PDF parsing
* DOCX parsing
* Resume extraction
* Resume embeddings
* Resume evaluation
* Resume profile generation
* Resume dashboard

### Output

```text
Candidate Profile
+
Resume Embeddings
+
Evaluation Metrics
```

---

## PRP2 — Job Intelligence Engine ✅

### Objective

Understand the job and compare it against the candidate.

### Features

* Job URL ingestion
* Job description parsing
* Job analysis
* Resume-job matching
* Match score generation
* Skill gap analysis
* Recommendation generation
* Job evaluation

### Output

```text
Job Analysis
+
Match Analysis
+
Recommendations
+
Evaluation Metrics
```

---

## PRP3 — Resume Tailoring Engine 🚧

### Objective

Generate ATS-optimized resumes without hallucinating information.

### Features

* Resume tailoring
* ATS optimization
* Professional summary rewriting
* Experience optimization
* Project optimization
* Skill optimization
* Match score improvement
* Resume evaluation
* Resume versioning
* LaTeX generation
* PDF generation

### Rules

ResumeForge AI MUST NEVER invent:

* companies
* projects
* technologies
* certifications
* years of experience
* work experience

ResumeForge AI MAY:

* rewrite
* reorder
* summarize
* optimize
* emphasize

existing candidate information.

### Output

```text
Tailored Resume
+
ATS Score
+
Improved Match Score
+
LaTeX Source
+
Compiled PDF
```

---

## PRP4 — Cover Letter Engine

### Features

* Personalized cover letters
* Company-specific motivation
* Experience alignment
* Skills alignment

---

## PRP5 — Interview Preparation Engine

### Features

* Technical questions
* Behavioral questions
* Company questions
* Weakness analysis
* Preparation roadmap

---

## PRP6 — Export Engine

### Features

* PDF export
* DOCX export
* LaTeX export
* Application package export

---

# Technology Strategy

---

## Frontend

* React
* TypeScript
* Vite
* Tailwind CSS
* Zustand
* TanStack Query

---

## Backend

* Python 3.9
* FastAPI
* SQLAlchemy
* Alembic
* Pydantic

---

## AI

```env
PRIMARY_MODEL=gemini-3.5-flash
SECONDARY_MODEL=gemini-2.5-flash
FALLBACK_MODEL=gemini-2.5-flash-lite

EMBEDDING_MODEL=text-embedding-004
```

---

## Databases

* PostgreSQL
* Qdrant

---

## Infrastructure

* Docker
* Docker Compose
* GitHub Actions
* AWS EC2

---

# Success Criteria

A successful ResumeForge workflow should:

Input:

* Resume
* Job Description

Output:

* Match Score
* Tailored Resume
* ATS Evaluation
* Compiled PDF
* Cover Letter
* Interview Questions
* Preparation Plan
* Export Package

while:

* preserving factual correctness
* supporting human approval
* maintaining observability
* remaining production ready

---

# Ultimate Goal

Transform:

```text
Resume
+
Job Description
```

into:

```text
Complete Application Package
```

in minutes instead of hours.