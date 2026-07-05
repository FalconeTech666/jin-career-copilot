# Jin Career Copilot

Jin is a local career assistant prototype for turning a vacancy into a structured application package: vacancy analysis, requirement extraction, profile matching, CV draft, cover letter draft, and interview preparation.

The goal is not to replace career judgment. The goal is to make career work repeatable, evidence-based, and calm: one place for role analysis, personal positioning, application drafts, and follow-up tracking.

## What It Does

- Career dialogue for role strategy, recruiter replies, interview prep, and positioning.
- Vacancy-to-package pipeline with clear progress stages.
- Local-first data model with SQLite.
- Optional model providers: offline mode, Ollama, LM Studio, or an OpenAI-compatible endpoint.
- Desktop-like launch mode through a local browser window.
- Product documentation: business analysis, system analysis, SRS, UX, architecture, data model, roadmap, and QA/security notes.

## Why This Project Exists

Most CV tools start from a document. Jin starts from the actual career decision:

1. What does this role really require?
2. Which parts of my profile are relevant?
3. Which claims can I defend in an interview?
4. What should be changed in the CV for this specific vacancy?
5. What should be written to the recruiter?

## Tech Stack

- Python standard library
- SQLite
- Static HTML/CSS/JavaScript
- Local HTTP server
- Optional local LLM integration

No cloud service is required for the basic workflow.

## Run Locally

```powershell
run-jin.cmd
```

Open:

```text
http://127.0.0.1:8787
```

Desktop-like mode:

```powershell
run-jin-desktop.cmd
```

## Configuration

Create `config.json` from `config.sample.json` if you want to connect a local or OpenAI-compatible model.

Never commit `config.json`, local databases, exported CVs, API keys, or personal career data.

## Repository Scope

This public version contains the application code, interface assets, and sanitized documentation.

It intentionally excludes:

- local SQLite databases;
- exported CV/application drafts;
- private career memory;
- API keys and model credentials;
- personal documents.

## Status

Prototype / MVP. The next product step is improving the end-to-end vacancy workflow, export formats, and a cleaner agent memory model.
