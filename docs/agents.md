# ResumeForge AI - Agent Architecture

## Agent Philosophy

ResumeForge AI is built using an Agent-Based AI architecture.

Instead of using one giant prompt and one giant model call, the system is decomposed into specialized agents.

Each agent has:

* one responsibility
* explicit inputs
* explicit outputs
* structured outputs
* evaluation metrics
* observability
* retry mechanisms
* failure handling

---

# Current Architecture

ResumeForge AI currently uses:

```text
Service Layer
        ↓
Specialized Agents
        ↓
Repositories
        ↓
Databases
```

Current orchestration:

* ResumeService
* JobService
* EvaluationService

---

# Future Architecture

Future versions may introduce:

```text
LangGraph Multi-Agent Orchestration
```

when:

* multiple agents collaborate
* branching workflows exist
* checkpoints become necessary
* human approval nodes increase

---

# Current Agent Workflow

```text
Resume Agent
        ↓
Job Analysis Agent
        ↓
Match Analysis
```

---

# Future Agent Workflow

```text
Resume Agent
        ↓
Job Analysis Agent
        ↓
Match Analysis Agent
        ↓
Gap Analysis Agent
        ↓
Resume Tailoring Agent
        ↓
Cover Letter Agent
        ↓
Interview Agent
        ↓
Preparation Agent
        ↓
Human Approval Agent
        ↓
Export Agent
```

---

# Model Hierarchy

ResumeForge AI uses:

```text
PRIMARY_MODEL
        ↓
SECONDARY_MODEL
        ↓
FALLBACK_MODEL
```

Current standard:

```env
PRIMARY_MODEL=gemini-3.5-flash
SECONDARY_MODEL=gemini-2.5-flash
FALLBACK_MODEL=gemini-2.5-flash-lite

EMBEDDING_MODEL=text-embedding-004
```

---

# Agent Execution Lifecycle

Every agent execution performs:

```text
Input Validation
        ↓
Prompt Loading
        ↓
Primary Model Execution
        ↓
Retry Logic
        ↓
Fallback Logic
        ↓
Output Validation
        ↓
Evaluation
        ↓
Persistence
        ↓
Observability
```

---

# Agent Observability

Every agent execution creates an AgentRun.

Stored metadata:

* agent_name
* model_used
* prompt_version
* raw_llm_response
* validation_errors
* retry_count
* execution_time_ms
* status
* error_message

---

# 1. ResumeAgent

## Purpose

Understand the candidate.

---

## Input

* PDF Resume
* DOCX Resume
* Raw Text

---

## Responsibilities

Extract:

* candidate type
* seniority
* years of experience
* skills
* projects
* experience
* education
* certifications
* domains
* strengths
* weaknesses
* career summary

Generate:

* resume embeddings

Persist:

* parsed resume
* embeddings
* evaluations

---

## Output

```json
{
    "candidate_type": "",
    "seniority": "",
    "years_of_experience": 0,
    "primary_stack": [],
    "secondary_stack": [],
    "experience": [],
    "projects": [],
    "education": [],
    "domains": [],
    "strengths": [],
    "weaknesses": [],
    "career_summary": ""
}
```

---

## Evaluation

Measure:

* extraction completeness
* extraction accuracy
* parsing quality
* embedding status

---

# 2. JobAnalysisAgent

## Purpose

Understand the job and compare it against the candidate.

---

## Input

* Job URL
* Job Description
* Resume Profile

---

## Responsibilities

Extract:

* title
* company
* location
* experience requirements
* technologies
* domain knowledge
* responsibilities

Calculate:

* match score
* matched skills
* missing skills

Generate:

* strengths
* weaknesses
* recommendations

Persist:

* parsed_job_json
* match analysis
* evaluations

---

## Output

```json
{
    "job_details": {
        "title": "",
        "company": "",
        "location": "",
        "technologies": [],
        "experience_requirements": []
    },
    "match_analysis": {
        "match_score": 0,
        "matched_skills": [],
        "missing_skills": [],
        "strengths": [],
        "weaknesses": [],
        "recommendations": []
    }
}
```

---

## Evaluation

Measure:

* parsing accuracy
* skill extraction quality
* match confidence
* recommendation quality
* processing latency

---

# 3. MatchAnalysisAgent

(Future)

## Purpose

Perform deep semantic resume-job analysis.

---

## Input

* Resume Profile
* Job Analysis

---

## Responsibilities

Calculate:

* semantic similarity
* ATS score
* skill overlap
* experience overlap
* recommendation confidence

---

## Output

```json
{
    "semantic_score": 0,
    "ats_score": 0,
    "recommendations": []
}
```

---

# 4. GapAnalysisAgent

(Future)

## Purpose

Identify candidate gaps.

---

## Responsibilities

Identify:

* missing skills
* missing technologies
* missing projects
* missing keywords
* missing experience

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

# 5. ResumeTailoringAgent

(PRP3)

## Purpose

Generate ATS-optimized resumes.

---

## Input

* Resume Profile
* Job Analysis
* Match Analysis

---

## Rules

MUST NEVER invent:

* companies
* projects
* certifications
* technologies
* years of experience
* work history

MAY:

* rewrite
* reorder
* summarize
* emphasize
* optimize

---

## Responsibilities

Generate:

* tailored summary
* tailored skills
* tailored projects
* tailored experience
* ATS optimization

Calculate:

* before score
* after score

Generate:

* LaTeX resume

---

## Output

```json
{
    "tailored_summary": "",
    "tailored_skills": [],
    "tailored_projects": [],
    "tailored_experience": [],
    "before_match_score": 0,
    "after_match_score": 0,
    "ats_score": 0
}
```

---

## Evaluation

Measure:

* ATS score
* keyword coverage
* match improvement
* factual correctness
* readability

---

# 6. CoverLetterAgent

(PRP4)

## Purpose

Generate personalized cover letters.

---

## Input

* Resume
* Job
* Match Analysis

---

## Output

```json
{
    "cover_letter": ""
}
```

---

# 7. InterviewAgent

(PRP5)

## Purpose

Generate interview preparation.

---

## Input

* Resume
* Job
* Missing Skills

---

## Output

```json
{
    "technical_questions": [],
    "behavioral_questions": [],
    "company_questions": []
}
```

---

# 8. PreparationAgent

(PRP5)

## Purpose

Generate study plans.

---

## Input

* Interview Questions
* Missing Skills

---

## Output

```json
{
    "plan": []
}
```

---

# 9. HumanApprovalAgent

(Future)

## Purpose

Keep the human in control.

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

# 10. ExportAgent

(PRP6)

## Purpose

Generate export packages.

---

## Responsibilities

Export:

* PDF
* DOCX
* LaTeX
* Application Package

---

# Agent Design Principles

Every agent must:

✓ Have one responsibility

✓ Produce structured outputs

✓ Support retries

✓ Support evaluation

✓ Support observability

✓ Support human approval

✓ Persist execution metadata

---

# Anti Patterns

Never:

✗ Create giant agents

✗ Create giant prompts

✗ Return free-form text

✗ Skip evaluations

✗ Skip observability

✗ Trust LLM outputs blindly

✗ Couple agents together

---

# Ultimate Goal

```text
Resume
        +
Job Description
                ↓
Multi-Agent Workflow
                ↓
Tailored Resume
                ↓
PDF
                ↓
Cover Letter
                ↓
Interview Preparation
                ↓
Human Approval
                ↓
Export Package
```