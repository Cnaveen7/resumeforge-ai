# ResumeForge AI - Future LangGraph Architecture

# Important Note

ResumeForge AI DOES NOT currently use LangGraph.

Current implementation uses:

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
* Future ResumeTailoringService

---

# Why This Document Exists

This document describes the future orchestration architecture once ResumeForge evolves into a large multi-agent system.

LangGraph will be introduced when:

* multiple agents collaborate
* branching increases
* retries become complex
* checkpoints become necessary
* human approval workflows expand

---

# Current Architecture

```text
Frontend
        ↓
API
        ↓
Services
        ↓
Agents
        ↓
Repositories
        ↓
Databases
```

Example:

```text
Resume Upload
        ↓
ResumeService
        ↓
ResumeAgent
        ↓
EvaluationService
        ↓
Persistence
```

Example:

```text
Job Input
        ↓
JobService
        ↓
JobAnalysisAgent
        ↓
EvaluationService
        ↓
Persistence
```

---

# Future LangGraph Architecture

Future architecture:

```text
Frontend
        ↓
API
        ↓
LangGraph Workflow
        ↓
Specialized Agents
        ↓
Repositories
        ↓
Databases
```

---

# Future Agent Graph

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

# Future Workflow State

Every node will receive:

```python
class WorkflowState(TypedDict):

    user_id: str

    resume_id: str

    job_id: str

    resume_profile: dict

    job_analysis: dict

    match_analysis: dict

    gap_analysis: dict

    tailored_resume: dict

    cover_letter: dict

    interview_questions: dict

    preparation_plan: dict

    approval_status: bool

    metadata: dict
```

---

# Future Workflow Nodes

---

## Resume Node

Input:

```text
Resume File
```

Output:

```text
Resume Profile
```

---

## Job Analysis Node

Input:

```text
Job URL
or
Job Description
```

Output:

```text
Job Analysis
```

---

## Match Analysis Node

Input:

```text
Resume Profile
+
Job Analysis
```

Output:

```text
Match Analysis
```

---

## Gap Analysis Node

Input:

```text
Match Analysis
```

Output:

```text
Skill Gaps
```

---

## Resume Tailoring Node

Input:

```text
Resume
+
Job
+
Match Analysis
```

Output:

```text
Tailored Resume
```

---

## Cover Letter Node

Input:

```text
Resume
+
Job
```

Output:

```text
Cover Letter
```

---

## Interview Node

Input:

```text
Resume
+
Job
```

Output:

```text
Interview Questions
```

---

## Preparation Node

Input:

```text
Interview Questions
+
Skill Gaps
```

Output:

```text
Preparation Plan
```

---

## Human Approval Node

Input:

```text
Generated Artifacts
```

Output:

```text
Approved
Rejected
Edited
```

---

## Export Node

Input:

```text
Approved Artifacts
```

Output:

```text
Application Package
```

---

# Future Branching Flow

Example:

```text
                    Match Analysis
                            ↓
                 +----------+----------+
                 ↓                     ↓
          Resume Tailoring      Cover Letter
                 ↓                     ↓
                 +----------+----------+
                            ↓
                    Interview Agent
                            ↓
                   Preparation Agent
                            ↓
                    Human Approval
                            ↓
                         Export
```

---

# Future Checkpoints

LangGraph checkpoints will support:

* retries
* resumability
* auditing
* observability
* human intervention

Example:

```text
Resume Analysis
        ✓

Job Analysis
        ✓

Match Analysis
        ✓

Resume Tailoring
        ✗

Resume From Checkpoint
```

---

# Future Human-In-The-Loop

Humans can:

```text
Approve

Reject

Edit

Retry
```

at any checkpoint.

---

# Future Memory

Possible memory layers:

* short-term workflow memory
* long-term user memory
* interview history
* resume history
* application history

---

# Future Observability

Every node execution records:

* model_used
* prompt_version
* raw_llm_response
* validation_errors
* retry_count
* execution_time_ms
* token_usage

---

# Future Failure Handling

Strategies:

* retries
* fallback models
* checkpoint recovery
* human escalation

---

# Future Multi-Agent Architecture

```text
Resume Agent
        ↓
Job Agent
        ↓
Match Agent
        ↓
Tailoring Agent
        ↓
Cover Letter Agent
        ↓
Interview Agent
        ↓
Human Approval Agent
        ↓
Export Agent
```

---

# When We Introduce LangGraph

LangGraph will only be introduced when:

✓ branching workflows become complex

✓ multiple agents collaborate

✓ checkpointing is required

✓ human approval increases

✓ service orchestration becomes difficult to maintain

---

# Current Status

```text
PRP1
✓ Service Orchestration

PRP2
✓ Service Orchestration

PRP3
✓ Service Orchestration

PRP4
Future Evaluation

PRP5
Future Evaluation

LangGraph
❌ Not Implemented Yet
```

---

# Design Principle

Current:

```text
Keep architecture simple.
```

Future:

```text
Introduce LangGraph only when complexity demands it.
```