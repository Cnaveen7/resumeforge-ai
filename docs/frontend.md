# ResumeForge AI - Frontend Architecture

## Frontend Philosophy

ResumeForge AI is a production-grade AI product.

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
* fast
* AI-first

---

# Technology Stack

* React
* TypeScript
* Vite
* TailwindCSS
* shadcn/ui
* Zustand
* TanStack Query
* React Router

---

# Frontend Folder Structure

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

---

# Application Layout

+------------------------------------+

| Sidebar                                |
| -------------------------------------- |
| Dashboard                              |
| Resume                                 |
| Job Analysis                           |
| Match Analysis                         |
| Resume Versions                        |
| Cover Letters                          |
| Interview Prep                         |
| Preparation Plans                      |
| Approval Queue                         |
| Exports                                |
| Settings                               |
| +------------------------------------+ |

+------------------------------------+
| Main Workspace                     |
+------------------------------------+

---

# Design System

Theme:

* monochrome
* grayscale
* subtle shadows
* glass effects
* modern typography

---

# Colors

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

Use:

* Inter
* Geist
* SF Pro

Rules:

* large headings
* comfortable spacing
* readable paragraphs
* minimal clutter

---

# Page 1

## Dashboard

Purpose:

Provide a complete overview.

---

Display:

### Statistics

* resumes analyzed
* jobs analyzed
* tailored resumes
* exported packages

---

### Recent Activity

Show:

* recent jobs
* recent resume versions
* recent exports

---

### Agent Status

Display:

```text
Resume Agent          ✓
JD Agent              ✓
Match Agent           ✓
Tailoring Agent       ✓
Overleaf Agent        ✓
Interview Agent       ✓
```

---

# Page 2

## Resume Page

Purpose:

Manage resumes.

---

Features:

* upload resume
* activate resume
* preview resume
* edit resume metadata

---

Display:

* experience
* skills
* projects
* education
* certifications

---

# Page 3

## Job Analysis Page

Purpose:

Analyze jobs.

---

Input:

* job URL
* raw job description

---

Display:

* company
* title
* responsibilities
* skills
* requirements
* ATS keywords

---

# Page 4

## Match Analysis Page

Purpose:

Compare resume against job.

---

Display:

### Match Score

Example:

```text
85%
```

---

Display:

* strengths
* weaknesses
* missing skills
* missing keywords
* ATS score

---

Display:

Charts:

* radar chart
* skill distribution
* keyword coverage

---

# Page 5

## Resume Versions Page

Purpose:

View resume changes.

---

Display:

Original Resume

↓

Tailored Resume

---

Features:

* side-by-side diff
* added keywords
* removed keywords
* ATS improvement

---

# Page 6

## Cover Letter Page

Purpose:

Review generated cover letters.

---

Display:

* generated letter
* highlighted sections
* editable content

---

Actions:

* edit
* regenerate
* approve

---

# Page 7

## Interview Preparation Page

Purpose:

Review interview preparation.

---

Display:

### Technical Questions

* Python
* React
* FastAPI
* AI

---

### Behavioral Questions

* leadership
* communication
* ownership

---

### System Design Questions

* HLD
* scalability
* databases

---

# Page 8

## Preparation Plan Page

Purpose:

Generate study plans.

---

Display:

### 1 Day Plan

### 3 Day Plan

### 7 Day Plan

---

Display:

* topics
* priority
* duration
* resources

---

# Page 9

## Human Approval Queue

Purpose:

Keep the human in control.

---

Display:

* match score
* tailored resume
* PDF preview
* cover letter
* interview questions
* preparation plan

---

Actions:

```text
Approve

Edit

Reject
```

---

# Page 10

## Export Center

Purpose:

Download application package.

---

Display:

Files:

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

# Page 11

## Settings

Purpose:

Configure ResumeForge.

---

Settings:

* preferred resume template
* ATS optimization
* AI model
* interview difficulty
* export format
* theme

---

# State Management

Use:

## Zustand

Store:

* user
* resume
* job
* analysis
* interview
* exports
* agent status

---

# Server State

Use:

## TanStack Query

Cache:

* API responses
* analysis results
* exports
* history

---

# Streaming

Support:

* AI progress updates
* agent execution status
* resume generation
* PDF compilation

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

Always provide:

* skeleton loaders
* progress indicators
* streaming status

Never show:

```text
Loading...
```

---

# Error Handling

Display:

* human readable errors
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

✓ simple

✓ minimal

✓ fast

✓ monochrome

✓ AI-first

✓ human-in-control

Never:

✗ bootstrap admin panels

✗ rainbow dashboards

✗ cluttered cards

✗ excessive animations

✗ flashy gradients

---

# Ultimate User Experience

Resume
+
Job Description
↓
AI Analysis
↓
Resume Tailoring
↓
PDF Generation
↓
Interview Preparation
↓
Human Approval
↓
Export Package

in a single, clean workspace.

---

## Job Intelligence Page

### Inputs

- Job URL
- Job Description

### Outputs

- Match Score
- Matched Skills
- Missing Skills
- Strengths
- Weaknesses
- Recommendations