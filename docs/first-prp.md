# ResumeForge AI - First PRP

# Feature

Resume Intelligence Engine

---

# User Story

As a job seeker,

I want to upload my resume,

so that ResumeForge AI can understand my professional profile and use it for resume tailoring, interview preparation, and application generation.

---

# Why This Feature?

The Resume Intelligence Engine is the foundation of the entire ResumeForge AI workflow.

Without understanding the candidate, the system cannot:

* calculate match scores
* identify skill gaps
* tailor resumes
* generate cover letters
* generate interview questions
* create preparation plans

---

# Feature Scope

V1 supports:

Input:

* PDF resumes
* DOCX resumes
* LaTeX resumes
* ZIP files containing LaTeX projects

Output:

* structured candidate profile
* resume embeddings
* extracted skills
* extracted projects
* extracted experience
* extracted education

---

# User Flow

User Uploads Resume
↓
Resume Stored
↓
Resume Parsed
↓
Resume Agent Executes
↓
Structured Resume Generated
↓
Resume Chunked
↓
Embeddings Generated
↓
Data Stored
↓
Resume Dashboard Updated

---

# Functional Requirements

The system must:

✓ upload resumes

✓ validate file types

✓ validate file sizes

✓ extract text

✓ extract resume sections

✓ extract skills

✓ extract projects

✓ extract education

✓ extract certifications

✓ generate embeddings

✓ store embeddings

✓ create candidate profile

---

# Supported Formats

* PDF
* DOCX
* TEX
* ZIP

---

# Backend Requirements

Implement:

```text id="e53xjk"
backend/

api/
services/
repositories/
agents/
prompts/
models/
schemas/
```

---

# Database Requirements

Create:

```text id="et7m0r"
users

resumes

resume_versions

agent_runs

evaluations
```

---

# Qdrant Requirements

Create collection:

```text id="p2jg7n"
resume_chunks
```

Store:

* chunk embeddings
* metadata
* resume sections

---

# AI Requirements

Use:

```text id="2xw8or"
Gemini 2.5
Gemini Embeddings
```

---

# Resume Agent

Responsibilities:

Extract:

* name
* email
* phone
* linkedin
* github
* skills
* experience
* projects
* education
* certifications

Return structured JSON.

---

# Structured Output

Example:

```json
{
  "name": "Naveen",
  "email": "example@email.com",
  "skills": [
    "React",
    "FastAPI",
    "Python"
  ],
  "experience": [
    {
      "company": "",
      "role": "",
      "years": ""
    }
  ],
  "projects": [],
  "education": [],
  "certifications": []
}
```

---

# Frontend Requirements

Create:

```text id="2oyf91"
Resume Page
```

Features:

* drag and drop upload
* upload progress
* resume preview
* extracted profile
* extracted skills
* extracted projects
* extracted experience
* embedding status

---

# API Requirements

Implement:

```text id="sl0oxl"
POST /api/v1/resumes/upload

GET /api/v1/resumes

GET /api/v1/resumes/{id}

GET /api/v1/resumes/active
```

---

# Evaluation Requirements

Evaluate:

## Completeness

```text id="is4d6v"
Extracted Fields
------------------
Expected Fields
```

---

## Accuracy

```text id="s4sq4f"
Correct Fields
-----------------
Extracted Fields
```

---

## Embedding Success

```text id="97yhmf"
Pass / Fail
```

---

# Testing Requirements

Implement:

## Unit Tests

* resume service
* resume repository
* resume agent

---

## Integration Tests

* PostgreSQL
* Qdrant
* Gemini

---

## API Tests

* upload
* retrieval
* validation

---

# Error Handling

Handle:

* invalid files
* unsupported formats
* parsing failures
* Gemini failures
* embedding failures
* database failures

---

# Non Functional Requirements

Requirements:

* async processing
* structured outputs
* logging
* retries
* observability
* evaluation
* testability

---

# Success Criteria

Input:

```text id="w7zmp0"
Resume.pdf
```

Output:

✓ candidate profile

✓ skills

✓ projects

✓ experience

✓ education

✓ embeddings

✓ dashboard visualization

---

# Explicit Constraints

Do NOT implement:

* job analysis
* resume tailoring
* cover letters
* interview preparation
* Overleaf
* browser automation
* LangGraph orchestration

Build only the Resume Intelligence Engine.
