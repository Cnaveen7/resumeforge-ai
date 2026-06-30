# ResumeForge AI - Database Schema

## Database Architecture

ResumeForge AI uses:

* PostgreSQL for relational data
* Qdrant for semantic search and embeddings

---

# PostgreSQL Schema

## users

Stores user account information.

| Column       | Type      |
| ------------ | --------- |
| id           | UUID      |
| email        | VARCHAR   |
| full_name    | VARCHAR   |
| linkedin_url | VARCHAR   |
| github_url   | VARCHAR   |
| created_at   | TIMESTAMP |
| updated_at   | TIMESTAMP |

---

## resumes

Stores uploaded resume metadata.

| Column        | Type      |
| ------------- | --------- |
| id            | UUID      |
| user_id       | UUID FK   |
| file_name     | VARCHAR   |
| file_type     | VARCHAR   |
| file_path     | TEXT      |
| raw_text      | TEXT      |
| parsed_resume | JSONB     |
| is_active     | BOOLEAN   |
| created_at    | TIMESTAMP |
| updated_at    | TIMESTAMP |

---

## resume_versions

Stores AI-generated tailored resume versions.

| Column            | Type      |
| ----------------- | --------- |
| id                | UUID      |
| resume_id         | UUID FK   |
| job_id            | UUID FK   |
| version_number    | INTEGER   |
| latex_source      | TEXT      |
| compiled_pdf_path | TEXT      |
| ats_score         | INTEGER   |
| created_at        | TIMESTAMP |

---

## job_descriptions

Stores job descriptions.

| Column             | Type      |
| ------------------ | --------- |
| id                 | UUID      |
| user_id            | UUID FK   |
| company_name       | VARCHAR   |
| role_title         | VARCHAR   |
| job_url            | TEXT      |
| source             | VARCHAR   |
| raw_description    | TEXT      |
| parsed_description | JSONB     |
| created_at         | TIMESTAMP |

---

## match_analysis

Stores resume-job analysis.

| Column          | Type      |
| --------------- | --------- |
| id              | UUID      |
| resume_id       | UUID FK   |
| job_id          | UUID FK   |
| match_score     | FLOAT     |
| matching_skills | JSONB     |
| missing_skills  | JSONB     |
| strengths       | JSONB     |
| weaknesses      | JSONB     |
| recommendations | JSONB     |
| created_at      | TIMESTAMP |

---

## cover_letters

Stores generated cover letters.

| Column     | Type      |
| ---------- | --------- |
| id         | UUID      |
| resume_id  | UUID FK   |
| job_id     | UUID FK   |
| content    | TEXT      |
| created_at | TIMESTAMP |

---

## interview_questions

Stores generated interview questions.

| Column               | Type      |
| -------------------- | --------- |
| id                   | UUID      |
| resume_id            | UUID FK   |
| job_id               | UUID FK   |
| technical_questions  | JSONB     |
| behavioral_questions | JSONB     |
| company_questions    | JSONB     |
| created_at           | TIMESTAMP |

---

## preparation_plans

Stores interview preparation plans.

| Column     | Type      |
| ---------- | --------- |
| id         | UUID      |
| resume_id  | UUID FK   |
| job_id     | UUID FK   |
| plan_type  | VARCHAR   |
| plan_data  | JSONB     |
| created_at | TIMESTAMP |

Examples:

* 1 Day Plan
* 3 Day Plan
* 7 Day Plan

---

## exports

Stores final export packages.

| Column            | Type      |
| ----------------- | --------- |
| id                | UUID      |
| user_id           | UUID FK   |
| resume_version_id | UUID FK   |
| cover_letter_id   | UUID FK   |
| export_path       | TEXT      |
| export_type       | VARCHAR   |
| created_at        | TIMESTAMP |

---

## agent_runs

Stores agent execution history.

| Column            | Type      |
| ----------------- | --------- |
| id                | UUID      |
| user_id           | UUID FK   |
| agent_name        | VARCHAR   |
| status            | VARCHAR   |
| input_data        | JSONB     |
| output_data       | JSONB     |
| execution_time_ms | INTEGER   |
| error_message     | TEXT      |
| created_at        | TIMESTAMP |

---

## evaluations

Stores GenAI evaluation metrics.

| Column         | Type      |
| -------------- | --------- |
| id             | UUID      |
| agent_run_id   | UUID FK   |
| metric_name    | VARCHAR   |
| metric_score   | FLOAT     |
| metric_details | JSONB     |
| created_at     | TIMESTAMP |

Examples:

* faithfulness
* relevance
* groundedness
* completeness
* ATS score

---

# Qdrant Collections

## resume_chunks

Stores resume embeddings.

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

Stores job description embeddings.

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

## interview_knowledge

Stores interview preparation knowledge.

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

users
↓
resumes
↓
resume_versions
↓
match_analysis
↓
cover_letters
↓
interview_questions
↓
preparation_plans
↓
exports

job_descriptions
↓
match_analysis

agent_runs
↓
evaluations

---

# Design Principles

* UUID primary keys everywhere
* JSONB for AI-generated structured outputs
* Soft-delete support in future
* Audit trail support in future
* Multi-user SaaS compatible
* Agent execution traceable
* Evaluation traceable
* Export reproducible

---

# Goal

The database should support:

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

while maintaining complete traceability.

---

## Job Table

| Field | Type |
|--------|------|
| id | UUID |
| title | String |
| company | String |
| location | String |
| job_url | String |
| job_description | Text |
| parsed_job_json | JSON |
| created_at | Timestamp |

---

## MatchAnalysis Table

| Field | Type |
|--------|------|
| id | UUID |
| resume_id | UUID |
| job_id | UUID |
| match_score | Integer |
| matched_skills | JSON |
| missing_skills | JSON |
| strengths | JSON |
| weaknesses | JSON |
| recommendations | JSON |
| created_at | Timestamp |