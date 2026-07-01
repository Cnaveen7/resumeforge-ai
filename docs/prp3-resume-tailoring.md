# PRP3 — Resume Tailoring Engine

# Objective

Build a production-grade AI Resume Tailoring Engine that transforms a
candidate resume into an ATS-optimized, job-specific resume while
preserving factual correctness.

The system must improve:

* ATS score
* keyword coverage
* relevance
* readability
* recruiter alignment

while NEVER hallucinating:

* companies
* projects
* experience
* certifications
* technologies

---

# Current Architecture

PRP3 continues the existing architecture.

Current:

```text
Frontend
        ↓
API
        ↓
ResumeTailoringService
        ↓
ResumeTailoringAgent
        ↓
EvaluationService
        ↓
Repositories
        ↓
Database
```

We do NOT introduce:

* LangGraph
* workflow engines
* orchestration frameworks

PRP3 extends PRP1 and PRP2.

---

# Inputs

Resume Tailoring requires:

```text
Active Resume
        +
Job Analysis
        +
Match Analysis
```

---

# User Flow

```text
Resume
        +
Job Description
                ↓
Resume Analysis
                ↓
Job Analysis
                ↓
Match Analysis
                ↓
Resume Tailoring
                ↓
ATS Evaluation
                ↓
Persistence
                ↓
Human Review
```

---

# Goals

The Resume Tailoring Engine should:

* improve ATS score
* improve keyword coverage
* improve recruiter readability
* improve semantic alignment
* preserve factual correctness

---

# Features

## Feature 1

Generate tailored professional summary.

---

## Feature 2

Optimize skills ordering.

---

## Feature 3

Optimize experience ordering.

---

## Feature 4

Optimize project ordering.

---

## Feature 5

Insert missing ATS keywords.

---

## Feature 6

Improve recruiter readability.

---

## Feature 7

Generate tailored resume version.

---

## Feature 8

Generate before/after ATS comparison.

---

## Feature 9

Generate keyword coverage report.

---

## Feature 10

Generate resume diff report.

---

# Resume Tailoring Rules

Allowed:

* rewrite summaries
* reorder sections
* reorder projects
* reorder skills
* improve wording
* insert existing skills
* insert ATS keywords

---

Forbidden:

* invent companies
* invent projects
* invent technologies
* invent certifications
* invent education
* invent years of experience
* invent responsibilities
* invent achievements

---

# Agent Architecture

PRP3 introduces:

```text
ResumeTailoringAgent
```

Responsibilities:

* analyze match gaps
* optimize ATS score
* optimize wording
* optimize ordering
* improve readability

---

# Prompt Structure

Prompt stored in:

```text
backend/prompts/
```

File:

```text
resume_tailoring_agent_v1.md
```

Prompt responsibilities:

* preserve facts
* optimize ATS
* optimize recruiter readability
* improve match score

---

# Database Changes

Add table:

```text
resume_versions
```

---

## resume_versions

| Field | Type |
|-------|------|
| id | UUID |
| resume_id | UUID |
| job_id | UUID |
| version_number | INTEGER |
| tailored_resume | JSONB |
| ats_score | INTEGER |
| keyword_coverage | FLOAT |
| created_at | TIMESTAMP |

---

# Agent Execution Metadata

Persist:

* model_used
* prompt_version
* raw_llm_response
* validation_errors
* retry_count
* execution_time_ms

inside:

```text
agent_runs
```

---

# Evaluation Metrics

Evaluate:

## ATS Score

```text
0-100
```

---

## Keyword Coverage

```text
matched_keywords
-------------------
required_keywords
```

---

## Semantic Similarity

```text
resume
      +
job
```

using embeddings.

---

## Readability

Measure:

* sentence quality
* recruiter readability
* clarity

---

## Factual Consistency

Verify:

* companies unchanged
* experience unchanged
* certifications unchanged
* technologies unchanged

---

# Frontend Requirements

Create page:

```text
Resume Tailoring
```

---

Display:

## Original Resume

Show:

* summary
* skills
* experience
* projects

---

## Tailored Resume

Show:

* optimized summary
* optimized skills
* optimized experience
* optimized projects

---

## Resume Diff

Display:

```text
OLD
        ↓
NEW
```

Highlight:

* added keywords
* reordered sections
* optimized wording

---

## ATS Dashboard

Display:

```text
Before ATS Score

↓

After ATS Score

↓

Improvement
```

Example:

```text
Before: 67

After: 89

Improvement: +22
```

---

## Keyword Coverage

Display:

* required keywords
* present keywords
* missing keywords

---

# Human Review

Users can:

```text
Approve

Edit

Reject
```

before export.

---

# Testing

Create tests for:

* ResumeTailoringAgent
* ResumeTailoringService
* API endpoints
* EvaluationService
* ATS calculations

---

# Acceptance Criteria

The implementation succeeds when:

✓ tailored resume generated

✓ ATS score improved

✓ keyword coverage improved

✓ factual consistency preserved

✓ evaluation generated

✓ resume version persisted

✓ agent metadata persisted

✓ human review supported

✓ no hallucinated experience

---

# Future Extensions

Future PRPs may add:

* cover letter generation
* PDF generation
* interview preparation
* export workflows
* LangGraph orchestration

Current PRP3 remains:

```text
Service-based orchestration only.
```