# deutsch-schreiben

> Work in progress — Phase 1 (Foundation).

A pipeline that turns German exam writing tasks into **trace-over practice sheets**:
the task is printed in black, a model answer in light gray, so the learner can write
over the answer by hand.

The first target is the writing part (*Schreiben*) of the **DTZ – Deutsch-Test für
Zuwanderer (B1)**. The design is meant to extend to B2 exams later through configuration.

## How it works (planned)

```
scan / PDF ──► extraction (OCR) ──► task.md ──► answer generation (Claude Code skill)
                                                     │
                                         automatic checks (LanguageTool, Leitpunkte,
                                         word count, letter format)
                                                     │
                                              human review gate
                                                     │
                                           build_docx.py ──► practice sheet (.docx)
```

## Why this project

Besides being a real tool for exam preparation, the project is a practical study of:

- **Agentic workflows** with Claude Code (skills, slash commands, review subagent)
- **Evaluation** of OCR tools and of LLM-generated text (ground truth, CER/WER, rubric checks)
- **LLMOps practices**: versioned prompts/skills, reproducible environments, CI
- **Human-in-the-loop** review before anything is printed

## Documentation

| Document | Purpose |
|---|---|
| [docs/status.md](docs/status.md) | Current state, next steps, open items |
| [docs/project-brief.md](docs/project-brief.md) | Goals, scope, sources, architecture, phases |
| [docs/adr/](docs/adr/) | Architecture Decision Records — *why* things are built this way |
| [docs/task-schema.md](docs/task-schema.md) | Structure of a task file |
| [docs/dvc.md](docs/dvc.md) | How data versioning with DVC is set up and used |
| [docs/verification/](docs/verification/) | Records of setup checks and tests |
| [docs/setup.md](docs/setup.md) | How to reproduce the development environment |
| [docs/environment.md](docs/environment.md) | Recorded baseline of the reference machine |
| [CLAUDE.md](CLAUDE.md) | Context and working rules for Claude Code |

## Licensed content

Material from commercial exam-preparation books (model answers, phrase lists, scans)
is **not** part of this repository. See [ADR 0002](docs/adr/0002-public-private-content-split.md).

## Author

Anas Abdulhkim
