# ResumeForge AI - User Flow

## Core User Journey

The primary goal of ResumeForge AI is:

```text
Transform a generic resume into a tailored application package in minutes.
```

---

# Current Workflow (PRP1 + PRP2)

```text
Upload Resume
        ↓
Resume Intelligence
        ↓
Upload Job Description / Job URL
        ↓
Job Intelligence
        ↓
Match Analysis
        ↓
Recommendations
```

---

# Future Workflow (PRP3+)

```text
Resume
        +
Job Description
                ↓
Resume Intelligence
                ↓
Job Intelligence
                ↓
Match Analysis
                ↓
Resume Tailoring
                ↓
Cover Letter
                ↓
Interview Preparation
                ↓
Human Approval
                ↓
Export Package
```

---

# User Registration Flow

```text
Open Application
        ↓
Create Account
        ↓
Login
        ↓
Complete Profile
        ↓
Upload Resume
        ↓
Open Dashboard
```

---

# PRP1 — Resume Upload Flow

## Step 1

User opens:

```text
Resume Workspace
```

---

## Step 2

User uploads:

* PDF
* DOCX

---

## Step 3

ResumeService executes.

```text
Upload
        ↓
Extract Text
        ↓
ResumeAgent
        ↓
EvaluationService
        ↓
Embeddings
        ↓
Persistence
```

---

## ResumeAgent extracts

* candidate type
* seniority
* years of experience
* skills
* projects
* education
* certifications
* domains
* strengths
* weaknesses
* career summary

---

## Stored Data

Persist:

* resume metadata
* parsed resume
* embeddings
* evaluations
* agent execution metadata

---

## Result

Display:

* profile summary
* skills
* experience
* strengths
* weaknesses
* evaluations

---

# PRP2 — Job Intelligence Flow

## Step 1

User opens:

```text
Job Intelligence
```

---

## Step 2

User chooses:

* Job URL
or
* Job Description

---

## Validation

Analyze button enabled only when:

```text
active resume exists
        AND
(
job URL exists
OR
job description > 50 chars
)
```

---

## Step 3

JobService executes.

```text
Job Input
        ↓
JobAnalysisAgent
        ↓
Validation
        ↓
Match Analysis
        ↓
EvaluationService
        ↓
Persistence
```

---

## JobAnalysisAgent extracts

* title
* company
* location
* technologies
* experience requirements
* responsibilities

---

## Match Analysis generates

* match score
* matched skills
* missing skills
* strengths
* weaknesses
* recommendations

---

## Stored Data

Persist:

* parsed_job_json
* match analysis
* evaluations
* AgentRun metadata

---

## Result

Display:

* match score
* matched skills
* missing skills
* strengths
* weaknesses
* recommendations
* evaluation metrics
* recent analyses

---

# PRP3 — Resume Tailoring Flow

## Step 1

User selects:

```text
Resume
        +
Job Analysis
```

---

## Step 2

ResumeTailoringService executes.

```text
Resume
        +
Job Analysis
        +
Match Analysis
                ↓
ResumeTailoringAgent
                ↓
Validation
                ↓
ATS Evaluation
                ↓
Persistence
```

---

## ResumeTailoringAgent actions

Allowed:

* rewrite summary
* reorder experience
* reorder projects
* optimize skills
* optimize ATS keywords
* improve readability

Forbidden:

* invent companies
* invent projects
* invent technologies
* invent certifications
* invent experience

---

## Generated Output

```text
Tailored Summary
        +
Tailored Skills
        +
Tailored Projects
        +
ATS Score
        +
Improved Match Score
```

---

## Stored Data

Persist:

* tailored resume
* ATS score
* before score
* after score
* evaluations
* AgentRun metadata

---

## Result

Display:

* original resume
* tailored resume
* score improvement
* ATS score
* keyword improvements

---

# PRP4 — Cover Letter Flow

```text
Resume
        +
Job
                ↓
CoverLetterAgent
                ↓
Evaluation
                ↓
Persistence
```

Generate:

* introduction
* experience alignment
* company alignment
* closing statement

---

# PRP5 — Interview Flow

```text
Resume
        +
Job
                ↓
InterviewAgent
                ↓
Evaluation
                ↓
Persistence
```

Generate:

* technical questions
* behavioral questions
* company questions

---

# Preparation Plan Flow

```text
Interview Questions
        +
Missing Skills
                ↓
PreparationAgent
                ↓
Persistence
```

Generate:

* 1 day plan
* 3 day plan
* 7 day plan

---

# Human Approval Flow

Users review:

* match analysis
* tailored resume
* ATS score
* cover letter
* interview questions
* preparation plans

---

## User Actions

```text
Approve
Edit
Reject
```

---

# Export Flow

If approved:

```text
Resume
        +
Cover Letter
        +
Interview Questions
        +
Preparation Plan
                ↓
Export Package
```

Generate:

* PDF
* DOCX
* LaTeX
* ZIP package

---

# Dashboard Flow

Dashboard displays:

* active resume
* recent analyses
* match scores
* tailored resumes
* ATS scores
* cover letters
* interview sessions
* preparation plans
* exports

---

# Error Handling Flow

Errors:

* upload failures
* parsing failures
* AI failures
* validation failures
* evaluation failures
* export failures

---

## Error Strategy

Always:

```text
Show User Error
        ↓
Log Error
        ↓
Persist AgentRun
        ↓
Allow Retry
        ↓
Preserve State
```

---

# Observability Flow

Every agent execution records:

* model_used
* prompt_version
* raw_llm_response
* validation_errors
* retry_count
* execution_time_ms

---

# Future Workflow Engine

Current:

```text
Service-based orchestration
```

Future:

```text
LangGraph orchestration
```

LangGraph will be introduced when:

* branching workflows increase
* human approval grows
* checkpoints become necessary
* multi-agent coordination becomes complex

---

# Success Criteria

Input:

* Resume
* Job Description

Output:

* Match Analysis
* Tailored Resume
* ATS Evaluation
* Cover Letter
* Interview Preparation
* Export Package

while maintaining:

* correctness
* observability
* reproducibility
* human control