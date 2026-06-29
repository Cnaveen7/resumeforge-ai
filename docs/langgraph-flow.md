# ResumeForge AI - LangGraph Workflow

## Why LangGraph?

ResumeForge AI is a multi-agent system.

A simple sequential Python script would quickly become difficult to maintain because of:

* multiple agents
* branching logic
* retries
* human approval
* state persistence
* error recovery
* future memory support

LangGraph provides:

* state management
* orchestration
* branching
* interrupts
* retries
* persistence
* human-in-the-loop workflows

---

# High Level Workflow

START
↓
Resume Analysis Agent
↓
Job Description Agent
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
Export Agent
↓
END

---

# State Definition

The workflow state contains:

```python
class ResumeForgeState(TypedDict):

    user_id: str

    resume_id: str

    job_id: str

    resume_profile: dict

    job_description: dict

    match_analysis: dict

    gap_analysis: dict

    tailored_resume: dict

    generated_pdf: str

    cover_letter: str

    interview_questions: dict

    preparation_plan: dict

    approval_status: bool

    export_path: str

    errors: list
```

---

# Node 1

## Resume Analysis Agent

Input:

* uploaded resume

Output:

* structured resume profile

Updates:

```text
state.resume_profile
```

---

# Node 2

## Job Description Agent

Input:

* job URL
* job description

Output:

* parsed job information

Updates:

```text
state.job_description
```

---

# Node 3

## Match Analysis Agent

Input:

* resume profile
* job description

Output:

* match score
* strengths
* weaknesses

Updates:

```text
state.match_analysis
```

---

# Node 4

## Gap Analysis Agent

Input:

* resume profile
* job description

Output:

* missing skills
* missing keywords
* missing experience

Updates:

```text
state.gap_analysis
```

---

# Node 5

## Resume Tailoring Agent

Input:

* resume
* match analysis
* gap analysis

Output:

* tailored resume

Updates:

```text
state.tailored_resume
```

---

# Node 6

## Overleaf Agent

Input:

* tailored resume

Output:

* compiled PDF

Updates:

```text
state.generated_pdf
```

---

# Node 7

## Cover Letter Agent

Input:

* resume
* job description

Output:

* cover letter

Updates:

```text
state.cover_letter
```

---

# Node 8

## Interview Agent

Input:

* resume
* job description

Output:

* interview questions

Updates:

```text
state.interview_questions
```

---

# Node 9

## Preparation Agent

Input:

* interview questions
* missing skills

Output:

* preparation plan

Updates:

```text
state.preparation_plan
```

---

# Node 10

## Human Approval Node

Input:

* generated artifacts

Displays:

* tailored resume
* PDF
* cover letter
* interview questions
* preparation plan

Actions:

* approve
* edit
* reject

Updates:

```text
state.approval_status
```

---

# Node 11

## Export Agent

Input:

* approved artifacts

Output:

* export package

Updates:

```text
state.export_path
```

---

# Workflow Diagram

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
Overleaf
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

# Conditional Edges

## Match Score Branching

If:

```text
match_score < 60
```

then:

```text
skip resume tailoring
```

and show:

```text
low match warning
```

---

If:

```text
match_score >= 60
```

then:

```text
continue workflow
```

---

# Human Approval Branch

Approve:

```text
Human Approval
        ↓
Export
```

---

Reject:

```text
Human Approval
        ↓
Revision Queue
```

---

Edit:

```text
Human Approval
        ↓
Resume Tailoring
```

---

# Retry Strategy

If agent execution fails:

```text
retry_count < 3
```

Retry:

* AI generation
* vector retrieval
* browser automation
* PDF compilation

---

# Persistence

Store:

* workflow state
* agent executions
* outputs
* errors
* evaluation metrics

in PostgreSQL.

---

# Observability

Track:

* agent execution time
* token usage
* retries
* failures
* approval decisions
* evaluation scores

---

# Future Extensions

Future LangGraph features:

* long-term memory
* MCP
* browser agents
* multi-agent collaboration
* human feedback learning
* autonomous resume optimization

---

# Design Principles

Always:

✓ Use structured outputs

✓ Maintain state

✓ Support branching

✓ Support retries

✓ Support interrupts

✓ Support human approval

✓ Support evaluation

Never:

✗ Use one giant agent

✗ Use one giant prompt

✗ Use free-form state

✗ Couple agents tightly

---

# Ultimate Goal

Resume
+
Job Description
↓
LangGraph Multi-Agent Workflow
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
