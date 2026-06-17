# AI Coder Setup — Read & Execute This File

> This is a self-executing setup document.
> When given to any AI coding assistant (Roo Code, Cursor, Windsurf, Cline, etc.),
> it should read this file fully and then create all folders and files listed below
> inside the current project directory. Do not skip any section.

---

## Instructions for the AI

1. Read this entire file before doing anything
2. Create every folder and file listed in the **Project Structure** section
3. Populate each file with the starter content defined in this document
4. Confirm when done with a list of what was created

---

## Core Behaviour Rules (Always Active)

These rules apply to every single task in this project from now on:

- **Always read `/ai/memory/` and `/ai/data-schema/` at the start of every task, and edit them if needed at any point**
- **Read and write in batches** — never try to process the whole codebase at once
- **Check all related files** before changing anything
- **Never hardcode styles, colors, fonts, or themes** — always use theme-aware tokens
- **Split code into small focused files** — one responsibility per file
- **Update memory as you go** — after any meaningful change, update `progress.md` and any schema file that was affected. Do not wait until asked
- **Never recreate what already exists** — always check `environment.md` first
- **Never delete files** without being explicitly asked
- **Never modify dependency files** without asking first
- **If a task touches more than 5 files** — write a plan in `/ai/plans/`, get approval, then execute
- **If uncertain about anything** — add it to `questions.md` and ask the developer to answer before proceeding
- **Write tests after every coding task** — create a test file in `/ai/testing/` with clear, direct test steps (Test 1, Test 2, etc.) including what to do, what should happen, what to focus on, and quick questions. Keep tests short but thorough enough to catch problems. Tell the tester to run the tests and report back results

---

## Project Structure to Create

Create the following inside the project root:

```
/ai/
├── SETUP_AI_CODER.md         ← copy this file here after setup
├── memory/
│   ├── README.md
│   ├── project-overview.md
│   ├── environment.md
│   ├── decisions.md
│   ├── progress.md
│   └── questions.md
├── data-schema/
│   ├── README.md
│   ├── variables.md
│   ├── models.md
│   └── api-contracts.md
├── plans/
│   └── README.md
└── testing/
    └── README.md
```

---

## File Contents to Generate

### `/ai/memory/README.md`

```markdown
# memory/

Active working memory for the AI assistant.
Read all files in this folder at the start of every task.
Update relevant files after every meaningful change.
```

---

### `/ai/memory/project-overview.md`

```markdown
# Project Overview

## What this project is
[AI: leave blank — developer will fill this in]

## Tech stack
[AI: leave blank — developer will fill this in]

## Key folders
[AI: scan the project structure and summarize the main directories and their purpose]

## Package manager
[AI: detect from lockfiles — pnpm-lock.yaml / yarn.lock / package-lock.json / pubspec.lock]

## Run commands
[AI: detect from package.json scripts, Makefile, or pubspec.yaml and list them here]

## Notes
[AI: add anything else important you noticed about the project structure]
```

---

### `/ai/memory/environment.md`

```markdown
# Environment & Tooling

## Virtual environment / runtime
[AI: scan the project root for .venv/, venv/, env/, .python-version, .nvmrc, .tool-versions
and fill in what exists. NEVER create a new venv if one already exists.]

- Python venv path: [e.g. .venv/ — detected or none]
- Node version: [detected from .nvmrc or package.json engines]
- Flutter/Dart SDK: [detected from pubspec.yaml]
- Other runtimes: [fill in if found]

## How to activate the environment
[AI: fill in the correct activation command based on what exists]

## How to run tests
[AI: detect from package.json test script, pytest config, flutter test, etc.]

## How to run the project
[AI: detect and fill in]

## Important: always use the existing environment above
Never run `python -m venv`, `conda create`, `npx create-*` or similar
unless explicitly asked by the developer.
```

---

### `/ai/memory/decisions.md`

```markdown
# Architecture & Design Decisions

A log of important decisions made during this project.
Update this whenever a non-obvious choice is made.

## Format
Each entry: date (if known), what was decided, and why.

---

[AI: leave blank for now — entries will be added as the project evolves]
```

---

### `/ai/memory/progress.md`

```markdown
# Progress Log

A running log of what has been completed. Update after every meaningful task.

## Format
- [date or session] — what was done, what files were changed, what is next

---

[AI: leave blank for now — fill in after first task is completed]
```

---

### `/ai/memory/questions.md`

```markdown
# Open Questions

A list of things the AI is uncertain about and needs the developer to answer before proceeding.
Add questions here instead of making assumptions. Do not proceed on uncertain items until answered.

## Format
- [date or session] — question — status (open / answered)

---

[AI: add questions here whenever something is unclear]
```

---

### `/ai/data-schema/README.md`

```markdown
# data-schema/

Source of truth for all data models, API contracts, and naming conventions.
Check these files before creating anything new. Update them when things change.
```

---

### `/ai/data-schema/variables.md`

```markdown
# Variable Names & Naming Conventions

This is the source of truth for naming across the project.
Always check this file before naming anything new.
Always update this file when a new significant variable, constant, or key is introduced.

## Naming conventions

| Type | Convention | Example |
|------|-----------|---------|
| Variables | camelCase | `userId`, `isLoading` |
| Constants | SCREAMING_SNAKE | `MAX_RETRY_COUNT` |
| Files | kebab-case | `user-profile.dart` |
| Classes | PascalCase | `UserProfile` |
| Private fields | _camelCase | `_controller` |

> Adjust the table above to match the project's actual conventions.

## Key variable names in use

[AI: scan the codebase and populate a table of important shared variable names,
their type, where they are defined, and what they represent]

| Variable | Type | Defined in | Purpose |
|----------|------|-----------|---------|
| | | | |
```

---

### `/ai/data-schema/models.md`

```markdown
# Data Models & Schemas

This is the source of truth for all data models, types, and schemas.
Check here before creating any new model. Update here when models change.

## Models

[AI: scan the project for existing models/types/interfaces/classes and document them here]

### Template format per model:

#### ModelName
- **File:** path/to/file
- **Fields:**
  | Field | Type | Required | Description |
  |-------|------|----------|-------------|
  | id | String | yes | Unique identifier |
- **Notes:** any special behavior, validation, or relationships

---
[AI: populate with discovered models, or leave with the template if none found yet]
```

---

### `/ai/data-schema/api-contracts.md`

```markdown
# API Contracts & Endpoints

Source of truth for all API calls, endpoint names, request/response shapes.
Check here before adding any new API call or modifying an existing one.

## Base URLs
[AI: scan for .env files, config files, constants files and fill in]

| Name | Value |
|------|-------|
| API_BASE_URL | [detected or TBD] |

## Endpoints

[AI: scan for existing API calls and document them here]

### Template format:

#### GET /example
- **Purpose:** what this endpoint does
- **Request params:** none / { param: type }
- **Response shape:** { field: type }
- **Used in:** path/to/file

---
[AI: populate with discovered endpoints, or leave with the template if none found yet]
```

---

### `/ai/plans/README.md`

```markdown
# plans/

Plan files for any task that touches more than 5 files or involves significant changes.
The AI must write a plan here and get developer approval before executing.

## File naming
Use a short descriptive name: `add-auth-flow.md`, `refactor-api-layer.md`

## Plan format
Each plan file should include:
- What is being done and why
- List of files that will be created, modified, or deleted
- Step-by-step execution order
- Anything the developer should know or decide before work starts
```

---

### `/ai/testing/README.md`

```markdown
# testing/

Manual test files for the developer to run after each feature or change.
The AI writes these. The developer runs them and reports results back.

## File naming
Name the file after the feature or part being tested: `auth-login.md`, `profile-edit.md`

## Test format
Each file contains numbered tests with: steps, expected outcome, what to watch for, and quick questions.
```

---

## Test File Template

When creating any file in `/ai/testing/`, always follow this format:

````markdown
# Tests: [Feature or Part Name]

> Run these tests after the recent changes and report back the results.
> For each test: follow the steps, note what happens, and answer the questions.

---

## Test 1: [Short name]

**Steps:**
1. [Exact action to take]
2. [Next action]
3. [Continue as needed]

**What should happen:**
- [Expected outcome]

**What should NOT happen:**
- [Things to watch for that would indicate a problem]

**Questions:**
- [ ] [Simple yes/no or short-answer question about what they observed]
- [ ] [Another question]

---

## Test 2: [Short name]

...repeat format...

---

## Report back
Once done, paste your answers to the questions above and describe anything unexpected.
The AI will review your answers and confirm whether everything is working correctly.
````

---

## What to Do After Creating the Files

1. Scan the project root and fill in `environment.md` with the actual detected environment — especially any existing venv, node version, or Flutter SDK
2. Scan the project and fill in `project-overview.md` with the detected stack, key folders, and run commands
3. Scan for existing models and fill in `data-schema/models.md`
4. Scan for existing API calls and fill in `data-schema/api-contracts.md`
5. Scan for naming patterns and fill in `data-schema/variables.md`
6. Copy this file to `/ai/SETUP_AI_CODER.md`
7. Confirm completion with a summary of everything created and discovered

---

## Reminder for Every Future Task

Before starting any task in this project:
1. Read `/ai/memory/environment.md` — use the existing environment, never recreate it
2. Read `/ai/memory/project-overview.md` — understand the context
3. Read `/ai/data-schema/variables.md` — use existing names, don't invent new ones
4. Read `/ai/data-schema/models.md` — use existing models, don't duplicate them
5. Check `/ai/memory/questions.md` — are there open questions that need answering first?
6. Do the task in small batches
7. Write a test file in `/ai/testing/` when coding is done
8. Update `/ai/memory/progress.md` when done
9. Update any schema or memory file that changed
