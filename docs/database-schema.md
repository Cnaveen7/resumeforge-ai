# ResumeForge AI - Database Schema

## Database Architecture

ResumeForge AI uses:

* PostgreSQL for relational data
* Qdrant for vector search and embeddings

---

# Design Principles

Database design goals:

* UUID primary keys
* timestamp auditing
* structured AI outputs
* observability
* reproducibility
* multi-user SaaS support
* evaluation tracking
* agent traceability

---

# PostgreSQL Schema

---

## users

Stores user account information.

| Column | Type |
|---|---|
| id | UUID |
| email | VARCHAR |
| full_name | VARCHAR |
| linkedin_url | VARCHAR |
| github_url | VARCHAR |
| created_at | TIMESTAMP |
| updated_at | TIMESTAMP |

---

## resumes

Stores uploaded resume information.

| Column | Type |
|---|---|
| id | UUID |
| user_id | UUID FK |
| file_name | VARCHAR |
| file_type | VARCHAR |
| file_path | TEXT |
| raw_text | TEXT |
| parsed_resume | JSONB |
| is_active | BOOLEAN |
| created_at | TIMESTAMP |
| updated_at | TIMESTAMP |

---

## jobs

Stores analyzed job information.

| Column | Type |
|---|---|
| id | UUID |
| user_id | UUID FK |
| title | VARCHAR |
| company | VARCHAR |
| location | VARCHAR |
| job_url | TEXT |
| raw_description | TEXT |
| parsed_job_json | JSONB |
| created_at | TIMESTAMP |
| updated_at | TIMESTAMP |

---

## match_analyses

Stores resume-job matching results.

| Column | Type |
|---|---|
| id | UUID |
| resume_id | UUID FK |
| job_id | UUID FK |
| match_score | INTEGER |
| matched_skills | JSONB |
| missing_skills | JSONB |
| strengths | JSONB |
| weaknesses | JSONB |
| recommendations | JSONB |
| created_at | TIMESTAMP |
| updated_at | TIMESTAMP |

---

## tailored_resumes

(PRP3)

Stores ATS-optimized resume versions.

| Column | Type |
|---|---|
| id | UUID |
| resume_id | UUID FK |
| job_id | UUID FK |
| before_match_score | INTEGER |
| after_match_score | INTEGER |
| tailored_summary | JSONB |
| tailored_skills | JSONB |
| tailored_experience | JSONB |
| tailored_projects | JSONB |
| ats_keywords_added | JSONB |
| remaining_skill_gaps | JSONB |
| latex_source | TEXT |
| compiled_pdf_path | TEXT |
| created_at | TIMESTAMP |
| updated_at | TIMESTAMP |

---

## cover_letters

(PRP4)

Stores generated cover letters.

| Column | Type |
|---|---|
| id | UUID |
| resume_id | UUID FK |
| job_id | UUID FK |
| content | TEXT |
| created_at | TIMESTAMP |

---

## interview_questions

(PRP5)

Stores generated interview questions.

| Column | Type |
|---|---|
| id | UUID |
| resume_id | UUID FK |
| job_id | UUID FK |
| technical_questions | JSONB |
| behavioral_questions | JSONB |
| company_questions | JSONB |
| created_at | TIMESTAMP |

---

## preparation_plans

(PRP5)

Stores interview preparation plans.

| Column | Type |
|---|---|
| id | UUID |
| resume_id | UUID FK |
| job_id | UUID FK |
| plan_type | VARCHAR |
| plan_data | JSONB |
| created_at | TIMESTAMP |

Examples:

* 1 Day Plan
* 3 Day Plan
* 7 Day Plan

---

## exports

(PRP6)

Stores generated export packages.

| Column | Type |
|---|---|
| id | UUID |
| user_id | UUID FK |
| export_type | VARCHAR |
| export_path | TEXT |
| created_at | TIMESTAMP |

---

## agent_runs

Stores all AI executions.

| Column | Type |
|---|---|
| id | UUID |
| user_id | UUID FK |
| agent_name | VARCHAR |
| status | VARCHAR |
| model_used | VARCHAR |
| prompt_version | VARCHAR |
| input_data | JSONB |
| output_data | JSONB |
| raw_llm_response | JSONB |
| validation_errors | JSONB |
| retry_count | INTEGER |
| execution_time_ms | INTEGER |
| error_message | TEXT |
| created_at | TIMESTAMP |

Example:

```json
{
    "agent_name": "JobAnalysisAgent",
    "model_used": "gemini-3.5-flash",
    "prompt_version": "v1",
    "retry_count": 1,
    "validation_errors": []
}
```

---

## evaluations

Stores AI evaluation metrics.

| Column | Type |
|---|---|
| id | UUID |
| agent_run_id | UUID FK |
| metric_name | VARCHAR |
| metric_score | FLOAT |
| metric_details | JSONB |
| version | VARCHAR |
| created_at | TIMESTAMP |

Examples:

* completeness
* faithfulness
* relevance
* ATS score
* match improvement
* skill gap reduction

---

# Qdrant Collections

---

## resume_chunks

(PRP1)

Stores resume embeddings.

Collection:

```text
resume_chunks
```

Metadata:

```json
{
    "user_id": "",
    "resume_id": "",
    "chunk_id": "",
    "section": "",
    "content": ""
}
```

---

## job_embeddings

(PRP2)

Stores job embeddings.

Collection:

```text
job_embeddings
```

Metadata:

```json
{
    "job_id": "",
    "company": "",
    "role": "",
    "skills": []
}
```

---

## tailored_resume_chunks

(PRP3)

Stores tailored resume embeddings.

Collection:

```text
tailored_resume_chunks
```

Metadata:

```json
{
    "resume_id": "",
    "job_id": "",
    "section": "",
    "content": ""
}
```

---

## interview_knowledge

(PRP5)

Stores interview preparation knowledge.

Collection:

```text
interview_knowledge
```

Metadata:

```json
{
    "job_id": "",
    "topic": "",
    "difficulty": "",
    "content": ""
}
```

---

# Entity Relationships

```text
users
   ↓
resumes
   ↓
jobs
   ↓
match_analyses
   ↓
tailored_resumes
   ↓
cover_letters
   ↓
interview_questions
   ↓
preparation_plans
   ↓
exports


agent_runs
   ↓
evaluations
```

---

# Workflow Traceability

ResumeForge maintains complete traceability:

```text
Resume
        +
Job
        ↓
Match Analysis
        ↓
Tailored Resume
        ↓
Cover Letter
        ↓
Interview Questions
        ↓
Preparation Plan
        ↓
Export Package
```

Every step records:

* AgentRun
* Evaluation
* Model Used
* Prompt Version
* Validation Errors
* Retry Count
* Execution Time

---

# Future Features

Planned additions:

* soft delete
* audit trails
* version history
* human approval tables
* workflow checkpoints
* LangGraph execution traces

---

# Goal

The database must support:

```text
Resume
        +
Job Description
                ↓
Analysis
                ↓
Tailoring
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
* reproducibility
* scalability
* auditability