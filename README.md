# ResumeForge AI 🚀

> An AI-powered Resume Intelligence Platform that analyzes resumes, tailors them to job descriptions, generates application materials, and prepares candidates for interviews.

---

## Vision

ResumeForge AI helps candidates transform a generic resume into a highly targeted application package.

Instead of manually:

* Reading job descriptions
* Comparing skills
* Modifying resumes
* Creating cover letters
* Preparing for interviews

ResumeForge AI automates the entire workflow while keeping the human in control.

---

## Core Workflow

```text
Job URL / Job Description
            ↓
      Analyze Job
            ↓
    Analyze Resume
            ↓
       Find Skill Gaps
            ↓
      Tailor Resume
            ↓
 Generate LaTeX Resume
            ↓
    Compile Resume PDF
            ↓
 Generate Cover Letter
            ↓
Generate Interview Questions
            ↓
Generate Preparation Plan
            ↓
      Human Approval
            ↓
          Export
```

---

## Tech Stack

### Frontend

* React
* TypeScript
* Vite
* Tailwind CSS v4
* Zustand
* TanStack Query

### Backend

* Python 3.9
* FastAPI
* SQLAlchemy
* Alembic
* Pydantic

### AI Stack

* Google Gemini 2.5 Flash
* Gemini Embeddings
* Prompt Engineering
* Retrieval Augmented Generation (RAG)

### Databases

* PostgreSQL
* Qdrant Vector Database

### Infrastructure

* Docker
* Docker Compose
* GitHub Actions
* AWS EC2

---

## Project Structure

```text
resumeforge-ai/

backend/
├── agents/
├── api/
├── core/
├── migrations/
├── models/
├── prompts/
├── repositories/
├── schemas/
├── services/
└── tests/

frontend/

docs/
├── product-vision.md
├── architecture.md
├── user-flow.md
├── database-schema.md
├── agents.md
├── langgraph-flow.md
├── frontend.md
├── coding-standards.md
├── evaluation.md
└── first-prp.md
```

---

## Current Features

### PRP1 — Resume Intelligence Engine

* Resume upload
* PDF/DOCX parsing
* AI profile extraction
* Resume evaluation
* Skill extraction
* Experience analysis
* Career summary generation
* Vector embedding generation
* Qdrant indexing
* Evaluation dashboard

---

## Planned Features

### PRP2 — Job Intelligence Engine

* Job description parsing
* Resume-job matching
* Skill gap analysis
* Match scoring

### PRP3 — Resume Tailoring Agent

* Resume rewriting
* ATS optimization
* Skill enhancement
* LaTeX resume generation

### PRP4 — Cover Letter Agent

* Personalized cover letter generation
* Company-specific customization

### PRP5 — Interview Preparation Agent

* Interview questions
* Preparation roadmap
* Weakness analysis

### PRP6 — Export Engine

* PDF generation
* DOCX generation
* Overleaf export

---

## Local Development

### Start databases

```bash
docker compose up -d
```

### Backend

```bash
cd backend

python -m venv venv
source venv/bin/activate

pip install -r requirements.txt

alembic upgrade head

uvicorn api.main:app --reload
```

### Frontend

```bash
cd frontend

npm install

npm run dev
```

---

## Environment Variables

Create a `.env` file:

```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/resumeforge

QDRANT_HOST=localhost
QDRANT_PORT=6333

GEMINI_API_KEY=your_api_key

PRIMARY_MODEL=gemini-2.5-flash
SECONDARY_MODEL=gemini-2.5-flash-lite
FALLBACK_MODEL=gemini-2.5-flash-lite

EMBEDDING_MODEL=text-embedding-004
```

---

## Development Principles

* Production-first architecture
* Layered architecture
* SOLID principles
* Repository pattern
* Service pattern
* Dependency injection
* Context engineering
* Human-in-the-loop AI

---

## License

MIT License