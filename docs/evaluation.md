# ResumeForge AI - Evaluation Framework

## Why Evaluation?

ResumeForge AI is a production-grade AI application.

Large Language Models are probabilistic systems.

They:

* hallucinate
* omit information
* produce inconsistent outputs
* optimize for fluency over correctness
* generate partially correct responses

Therefore:

```text
LLM output must NEVER be trusted blindly.
```

Every AI-generated artifact must be:

* validated
* evaluated
* scored
* persisted
* observable

---

# Evaluation Philosophy

ResumeForge AI evaluates:

* correctness
* completeness
* relevance
* faithfulness
* usefulness
* consistency
* observability

Evaluation occurs:

* during development
* during testing
* during production

---

# Evaluation Architecture

```text
User Input
        ↓
AI Agent
        ↓
Generated Output
        ↓
Validation Layer
        ↓
Evaluation Layer
        ↓
Evaluation Score
        ↓
Database
        ↓
Human Review
```

---

# Evaluation Categories

ResumeForge AI evaluates:

1. Resume Extraction
2. Job Analysis
3. Match Analysis
4. Gap Analysis
5. Resume Tailoring
6. Cover Letter Generation
7. Interview Generation
8. Preparation Plans
9. Workflow Performance
10. Agent Observability

---

# Evaluation Versioning

Every evaluation record stores:

```text
version
```

Example:

```text
1.0.0
1.1.0
2.0.0
```

This allows:

* metric evolution
* historical comparison
* regression analysis

---

# PRP1 — Resume Extraction Evaluation

## Goal

Determine whether the ResumeAgent extracted the resume correctly.

---

## Metrics

### Resume Completeness

Questions:

* Were all skills extracted?
* Were all experiences extracted?
* Were all projects extracted?
* Was education extracted?

Score:

```text
0-100
```

---

### Resume Accuracy

Questions:

* Were technologies correct?
* Were dates correct?
* Were company names correct?

Score:

```text
0-100
```

---

### Missing Information Rate

Formula:

```text
missing_fields
--------------
total_fields
```

---

### Embedding Status

Values:

```text
PASS
FAIL
```

---

# PRP2 — Job Analysis Evaluation

## Goal

Determine whether the JobAnalysisAgent understood the job.

---

## Metrics

### Job Parsing Accuracy

Checks:

* title
* company
* location
* technologies
* requirements

Score:

```text
0-100
```

---

### Skill Extraction Accuracy

Formula:

```text
correct_skills
--------------
expected_skills
```

---

### Match Score Confidence

Example:

```text
Match Score:
85

Confidence:
92
```

---

### Recommendation Quality

Questions:

* Are recommendations useful?
* Are recommendations actionable?
* Are recommendations realistic?

Score:

```text
0-100
```

---

### Processing Latency

Example:

```text
1500 ms
```

---

# Match Analysis Evaluation

## Goal

Determine whether resume-job matching is reasonable.

---

## Metrics

### Semantic Similarity

Uses:

```text
Resume Embeddings
+
Job Embeddings
```

Score:

```text
0.0 - 1.0
```

---

### ATS Compatibility

Score:

```text
0-100
```

---

### Skill Gap Accuracy

Formula:

```text
correct_missing_skills
----------------------
actual_missing_skills
```

---

### Recommendation Relevance

Score:

```text
0-100
```

---

# PRP3 — Resume Tailoring Evaluation

## Goal

Determine whether the tailored resume improved.

---

## Metrics

### ATS Score

Measures:

* keyword density
* keyword coverage
* formatting
* readability
* relevance

Score:

```text
0-100
```

---

### Match Improvement

Formula:

```text
after_match_score
-
before_match_score
```

Example:

```text
Before: 68
After: 89

Improvement: +21
```

---

### Keyword Coverage

Formula:

```text
keywords_present
----------------
keywords_required
```

---

### Resume Relevance

Questions:

* Was experience reordered?
* Were projects prioritized?
* Was the summary improved?

Score:

```text
0-100
```

---

### Factual Correctness

Checks:

* companies unchanged
* years unchanged
* projects unchanged
* technologies unchanged
* certifications unchanged

Score:

```text
PASS
FAIL
```

---

### Hallucination Detection

Questions:

* Were fake projects added?
* Were fake companies added?
* Were fake skills added?
* Were fake achievements added?

Score:

```text
PASS
FAIL
```

---

# PRP4 — Cover Letter Evaluation

## Goal

Determine cover letter quality.

---

## Metrics

### Personalization

Checks:

* company
* role
* candidate experience

Score:

```text
0-100
```

---

### Relevance

Score:

```text
0-100
```

---

### Readability

Score:

```text
0-100
```

---

### Hallucination Rate

Score:

```text
0-100
```

---

# PRP5 — Interview Evaluation

## Goal

Determine interview quality.

---

## Metrics

### Coverage

Checks:

* technical
* behavioral
* system design
* company specific

Score:

```text
0-100
```

---

### Difficulty Alignment

Checks:

* junior
* mid
* senior

Score:

```text
0-100
```

---

### Relevance

Score:

```text
0-100
```

---

# Preparation Plan Evaluation

## Goal

Determine study plan usefulness.

---

## Metrics

### Priority Quality

Questions:

* are important topics first?
* are weak areas prioritized?

Score:

```text
0-100
```

---

### Completeness

Score:

```text
0-100
```

---

### Practicality

Score:

```text
0-100
```

---

# Standard LLM Metrics

ResumeForge AI evaluates:

---

## Relevance

Question:

```text
Did the model answer the task?
```

---

## Faithfulness

Question:

```text
Did the model hallucinate?
```

---

## Groundedness

Question:

```text
Was the output grounded in source data?
```

---

## Completeness

Question:

```text
Was the response complete?
```

---

## Consistency

Question:

```text
Would repeated executions produce similar quality?
```

---

# Agent Observability Metrics

Every AgentRun tracks:

---

## Model Used

Example:

```text
gemini-3.5-flash
```

---

## Prompt Version

Example:

```text
v1
```

---

## Retry Count

Example:

```text
2
```

---

## Validation Errors

Example:

```json
[
    "Missing company",
    "Invalid title"
]
```

---

## Execution Time

Example:

```text
1450 ms
```

---

## Status

Values:

```text
SUCCESS
FAILED
RETRY
```

---

# Operational Metrics

Track:

---

## Latency

Example:

```text
2.4 seconds
```

---

## Token Usage

Track:

* input tokens
* output tokens
* total tokens

---

## Cost

Example:

```text
$0.02
```

---

## Retry Rate

Formula:

```text
retries
--------
executions
```

---

## Failure Rate

Formula:

```text
failures
--------
executions
```

---

# Human Evaluation

Humans remain the final evaluator.

Humans evaluate:

* correctness
* usefulness
* readability
* confidence
* factual accuracy
* approval

---

# Evaluation Storage

Stored in PostgreSQL:

```text
evaluations

id
agent_run_id
metric_name
metric_score
metric_details
version
created_at
```

---

# Evaluation Dashboard

Display:

* match scores
* ATS scores
* coverage scores
* faithfulness
* latency
* token usage
* retries
* failures
* hallucinations
* evaluation versions

---

# Success Criteria

ResumeForge AI targets:

```text
Match Score:
> 70

ATS Score:
> 85

Faithfulness:
> 90

Coverage:
> 90

Factual Correctness:
PASS

Human Approval:
PASS
```

---

# Design Principle

Never ask:

```text
Did the AI generate something?
```

Always ask:

```text
Did the AI generate something
correct,
useful,
measurable,
and reproducible?
```