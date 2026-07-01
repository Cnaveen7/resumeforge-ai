# ResumeForge AI - Frontend Architecture

# Frontend Philosophy

ResumeForge AI is a production-grade AI application.

The frontend should NOT feel like:

* an admin dashboard
* a CRUD application
* a bootstrap template
* a tutorial project

The frontend should feel like:

* ChatGPT
* Claude
* Cursor
* Linear
* Notion

Principles:

* clean
* minimal
* monochrome
* professional
* AI-first
* human-in-control

---

# Technology Stack

* React
* TypeScript
* Vite
* TailwindCSS v4
* shadcn/ui
* Zustand
* TanStack Query
* React Router

---

# Frontend Folder Structure

```text
frontend/src/

app/
pages/
features/
components/
hooks/
services/
store/
types/
utils/
assets/
```

---

# Application Architecture

Current:

```text
Sidebar
    ↓
Page
    ↓
Components
    ↓
Services
    ↓
API
```

Future:

```text
Sidebar
    ↓
Workspace
    ↓
Streaming AI Components
    ↓
Human Approval Components
```

---

# Application Layout

```text
+------------------------------------------------+

Sidebar

-------------------------------------------------

Dashboard
Resume Workspace
Job Intelligence
Resume Tailoring
Cover Letters
Interview Prep
Preparation Plans
Approval Queue
Exports
Settings

-------------------------------------------------

Main Workspace

+------------------------------------------------+
```

---

# Design System

Theme:

* monochrome
* grayscale
* subtle shadows
* modern typography
* soft borders
* minimal animations

---

# Color Palette

Background:

```text
#09090B
```

Surface:

```text
#18181B
```

Border:

```text
#27272A
```

Primary Text:

```text
#FAFAFA
```

Secondary Text:

```text
#A1A1AA
```

Success:

```text
#22C55E
```

Warning:

```text
#F59E0B
```

Error:

```text
#EF4444
```

---

# Typography

Preferred fonts:

* Inter
* Geist
* SF Pro

Rules:

* large headings
* generous spacing
* readable paragraphs
* minimal clutter

---

# Dashboard

## Purpose

Provide a complete project overview.

---

Display:

### Statistics

* total resumes
* total jobs
* total analyses
* total tailored resumes
* total exports

---

### Recent Activity

Show:

* recent resumes
* recent job analyses
* recent tailored resumes
* recent exports

---

### Agent Status

Display:

```text
Resume Agent           ✓
Job Analysis Agent     ✓
Resume Tailoring       ✓
Cover Letter           ✓
Interview Agent        ✓
```

---

# PRP1 — Resume Workspace

## Purpose

Manage candidate resumes.

---

Features:

* upload resume
* activate resume
* list resumes
* preview profile

---

Display:

* candidate type
* seniority
* experience
* skills
* projects
* education
* certifications
* strengths
* weaknesses
* career summary

---

Display evaluations:

* completeness
* extraction quality
* embedding status

---

# PRP2 — Job Intelligence

## Purpose

Analyze jobs and compare candidates.

---

Inputs:

* Job URL
* Job Description

---

Validation:

Enable Analyze only if:

```text
active resume exists
        AND
(
URL exists
OR
description > 50 chars
)
```

---

Display:

### Job Metadata

* title
* company
* location
* technologies
* experience requirements

---

### Match Score

Example:

```text
87%
```

---

### Matched Skills

```text
React
FastAPI
Docker
Redis
```

---

### Missing Skills

```text
Kubernetes
Terraform
AWS
```

---

### Strengths

* item list

---

### Weaknesses

* item list

---

### Recommendations

* item list

---

### Evaluations

Display:

* parsing accuracy
* skill extraction
* confidence
* recommendation quality
* latency

---

### Recent Analyses

Display history:

```text
Google
Amazon
Microsoft
Meta
```

---

# PRP3 — Resume Tailoring

## Purpose

Generate ATS-optimized resumes.

---

Inputs:

* Resume
* Job Analysis
* Match Analysis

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
* reordered experience
* ATS improvements

---

## ATS Dashboard

Display:

### Before

```text
67
```

### After

```text
89
```

### Improvement

```text
+22
```

---

## Keyword Coverage

Display:

```text
required
vs
present
```

---

## Remaining Skill Gaps

Display:

* missing skills
* missing experience

---

# PRP4 — Cover Letters

## Purpose

Review generated cover letters.

---

Display:

* generated letter
* highlighted sections
* company references
* candidate references

---

Actions:

```text
Edit

Regenerate

Approve
```

---

# PRP5 — Interview Preparation

## Purpose

Prepare candidates.

---

Display:

### Technical Questions

* Python
* FastAPI
* React
* AI

---

### Behavioral Questions

* leadership
* ownership
* communication

---

### Company Questions

* domain
* products
* competitors

---

# Preparation Plans

Display:

### 1 Day Plan

### 3 Day Plan

### 7 Day Plan

Include:

* topics
* priorities
* difficulty
* resources
* duration

---

# Human Approval Queue

## Purpose

Keep humans in control.

---

Display:

* match analysis
* tailored resume
* ATS score
* PDF preview
* cover letter
* interview questions
* preparation plans

---

Actions:

```text
Approve

Edit

Reject
```

---

# Export Center

## Purpose

Download application package.

---

Display:

* resume.pdf
* cover_letter.pdf
* interview_questions.pdf
* preparation_plan.pdf
* analysis_report.pdf

---

Actions:

```text
Download

Regenerate

Delete
```

---

# Settings

Configure:

* resume template
* ATS optimization
* AI model
* export format
* interview difficulty
* theme

---

# State Management

Use:

## Zustand

Store:

* user
* active_resume
* jobs
* analyses
* tailored_resumes
* interviews
* exports
* agent_status

---

# Server State

Use:

## TanStack Query

Cache:

* resumes
* jobs
* analyses
* evaluations
* exports
* history

---

# Streaming UI

Support:

* agent execution
* AI generation
* ATS evaluation
* PDF generation

Example:

```text
✓ Resume Analysis

✓ Job Analysis

✓ Match Analysis

⟳ Resume Tailoring

Waiting...
```

---

# Loading States

Always show:

* skeletons
* progress bars
* streaming status

Never show:

```text
Loading...
```

---

# Error Handling

Display:

* human-readable errors
* retry actions
* recovery suggestions

---

# Accessibility

Requirements:

* keyboard navigation
* screen readers
* color contrast
* focus states

---

# Design Principles

Always:

✓ minimal

✓ monochrome

✓ fast

✓ AI-first

✓ human-in-control

✓ production-grade

Never:

✗ bootstrap dashboards

✗ rainbow charts

✗ excessive animations

✗ cluttered cards

✗ tutorial UI

---

# Future UI Architecture

Current:

```text
Service-based orchestration
```

Future:

```text
LangGraph workflow visualizations
```

Possible additions:

* workflow graph viewer
* checkpoint viewer
* agent trace viewer
* human approval timeline

---

# Ultimate User Experience

```text
Resume
        +
Job Description
                ↓
AI Analysis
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

inside a single clean workspace.