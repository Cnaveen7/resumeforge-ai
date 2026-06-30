# ResumeForge AI - Agent Architecture

## Agent Philosophy

ResumeForge AI is built using an Agentic AI architecture.

Instead of using one large prompt and one AI call, the system is decomposed into specialized agents.

Each agent has:

* a single responsibility
* clear inputs
* clear outputs
* structured outputs
* evaluation metrics
* failure handling

Agents communicate through LangGraph orchestration.

---

# Agent Workflow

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

# 1. Resume Agent

## Purpose

Understand the candidate.

---

## Input

* PDF Resume
* DOCX Resume
* LaTeX Resume

---

## Responsibilities

Extract:

* name
* email
* experience
* skills
* education
* projects
* certifications
* achievements

---

## Output

```json
{
  "skills": [],
  "experience": [],
  "projects": [],
  "education": [],
  "certifications": []
}
```

---

## Evaluation

Measure:

* extraction completeness
* extraction accuracy
* missing fields

---

# 2. JD Analysis Agent

## Purpose

Understand the job description.

---

## Input

* Job URL
* Raw Job Description

---

## Responsibilities

Extract:

* company
* role
* responsibilities
* required skills
* preferred skills
* experience level
* ATS keywords

---

## Output

```json
{
  "company": "",
  "role": "",
  "skills": [],
  "keywords": [],
  "requirements": []
}
```

---

## Evaluation

Measure:

* extraction quality
* keyword recall
* completeness

---

# 3. Match Analysis Agent

## Purpose

Determine how well the candidate matches the job.

---

## Input

* Resume Profile
* Job Description

---

## Responsibilities

Calculate:

* match score
* strengths
* weaknesses
* ATS score
* semantic similarity

---

## Output

```json
{
  "match_score": 85,
  "ats_score": 90,
  "matching_skills": [],
  "missing_skills": [],
  "recommendations": []
}
```

---

## Evaluation

Measure:

* match quality
* semantic similarity
* recommendation quality

---

# 4. Gap Analysis Agent

## Purpose

Identify missing skills and opportunities.

---

## Input

* Resume
* Job Description

---

## Responsibilities

Identify:

* missing skills
* missing technologies
* missing projects
* missing keywords

---

## Output

```json
{
  "missing_skills": [],
  "missing_keywords": [],
  "missing_experience": []
}
```

---

## Evaluation

Measure:

* relevance
* completeness
* correctness

---

# 5. Resume Tailoring Agent

## Purpose

Create a job-specific resume.

---

## Input

* Resume
* Job Description
* Match Analysis
* Gap Analysis

---

## Responsibilities

Modify:

* summary
* skills
* projects
* experience
* achievements

Optimize:

* ATS compatibility
* keyword density
* readability

---

## Output

```json
{
  "tailored_summary": "",
  "tailored_skills": [],
  "tailored_projects": [],
  "ats_score": 95
}
```

---

## Evaluation

Measure:

* ATS score
* keyword coverage
* relevance
* readability

---

# 6. Overleaf Agent

## Purpose

Generate the final resume PDF.

---

## Input

* Tailored Resume
* LaTeX Template

---

## Responsibilities

Execute:

* open Overleaf
* modify LaTeX
* compile PDF
* download PDF

---

## Output

```json
{
  "pdf_path": "",
  "status": "success"
}
```

---

## Evaluation

Measure:

* compilation success
* formatting quality
* completeness

---

# 7. Cover Letter Agent

## Purpose

Generate personalized cover letters.

---

## Input

* Resume
* Job Description

---

## Responsibilities

Generate:

* introduction
* skills alignment
* company alignment
* conclusion

---

## Output

```json
{
  "cover_letter": ""
}
```

---

## Evaluation

Measure:

* personalization
* relevance
* readability

---

# 8. Interview Agent

## Purpose

Generate interview preparation material.

---

## Input

* Resume
* Job Description

---

## Responsibilities

Generate:

* technical questions
* behavioral questions
* system design questions
* company questions

---

## Output

```json
{
  "technical": [],
  "behavioral": [],
  "system_design": [],
  "company": []
}
```

---

## Evaluation

Measure:

* relevance
* difficulty
* coverage

---

# 9. Preparation Agent

## Purpose

Generate study plans.

---

## Input

* Interview Questions
* Missing Skills

---

## Responsibilities

Generate:

* 1 day plan
* 3 day plan
* 7 day plan

---

## Output

```json
{
  "plan": []
}
```

---

## Evaluation

Measure:

* usefulness
* prioritization
* completeness

---

# 10. Human Approval Agent

## Purpose

Keep the human in control.

---

## Input

* Tailored Resume
* PDF
* Cover Letter
* Interview Questions
* Study Plan

---

## Responsibilities

Allow:

* approve
* edit
* reject

---

## Output

```json
{
  "approved": true
}
```

---

# Agent Communication

Agents communicate through:

* LangGraph State
* Structured Outputs
* Tool Calls

Agents never communicate using free-form text.

---

# Agent Design Principles

Every agent must:

✓ Have one responsibility

✓ Produce structured outputs

✓ Support retries

✓ Support evaluation

✓ Support observability

✓ Support human intervention

---

# Anti Patterns

Never:

✗ Create one giant agent

✗ Use one giant prompt

✗ Return unstructured text

✗ Couple agents together

✗ Hardcode prompts

✗ Skip evaluation

---

# Ultimate Goal

Resume
+
Job Description
↓
Multi-Agent Workflow
↓
Tailored Resume
+
PDF
+
Cover Letter
+
Interview Preparation
↓
Human Approval
↓
Export Package

---

## JobAnalysisAgent

### Responsibilities

- Parse job descriptions
- Extract skills
- Extract experience requirements
- Extract technologies
- Compare against resume
- Calculate match score
- Find skill gaps
- Generate recommendations