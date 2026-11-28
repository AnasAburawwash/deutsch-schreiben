# Project brief

*Last updated: 2026-11-28*

## Goal

Produce printable practice sheets for the writing part of German exams.
Each sheet shows the task in **black** and a model answer in **light gray**, so the
learner trains by writing over the answer by hand.

Secondary goal: a maintainable, well-documented portfolio project demonstrating
agentic workflows, evaluation of OCR and LLM output, and reproducible engineering.

## Scope

**In scope (first version)**
- Exam: DTZ – Deutsch-Test für Zuwanderer, level B1, part *Schreiben*
- Input: photos and scanned PDFs of tasks, plus reference material from one
  exam-preparation book (see *Source material* below)
- Output: one `.docx` per task (or a combined set), ready to print

**Later**
- B2 exams (exam to be chosen) via a second skill and configuration
- Comparison of Claude with a local model for answer quality

**Out of scope**
- Speaking, listening and reading parts of the exam
- Automatic correction of handwritten practice

## Requirements for model answers

- Exactly at **B1 level**, matching the technique and phrases (*Redemittel*) of the
  preparation book — not native-level German.
- Cover **every Leitpunkt** of the task.
- Correct format for the text type (formal / semi-formal letter: Betreff, Anrede,
  Einleitung, Schluss, Gruß).

## Workflow (target)

1. Put a new scan into the inbox.
2. Extraction turns it into a task file (Markdown with metadata).
3. A Claude Code skill generates the model answer → `status: draft`.
4. Automatic checks: LanguageTool, Leitpunkt coverage, word count, letter format.
5. Human review in VS Code → owner sets `status: reviewed`.
6. `build_docx.py` renders reviewed tasks only.

## Agreed decisions

| Topic | Decision | Record |
|---|---|---|
| Tooling | Claude Code as the agent, local Python scripts | — |
| Environment | WSL2 Ubuntu, repo in Linux filesystem, uv, Docker Desktop | [ADR 0001](adr/0001-development-environment.md) |
| Licensed content | Public code repo, private content kept separately | [ADR 0002](adr/0002-public-private-content-split.md) |
| Sheet layout | Task in black, answer in light gray | — (details in Phase 5) |
| Review | Automatic checks + human gate via `status` field | — (details in Phase 4) |
| Language | Docs/code in English, exam content in German | — |
| Tracking | GitHub Projects board, issues, milestones per phase | — |

## Phases

| # | Phase | Content | Status |
|---|---|---|---|
| 1 | Foundation | Environment, repo, ADRs 0001–0002, docs | in progress |
| 2 | Extraction | OCR benchmark on book pages → tool decision (ADR) | planned |
| 3 | Knowledge | Book → skill references (technique, Redemittel, model answers) | planned |
| 4 | Generation & review | Skill, slash command, automatic checks, review gate | planned |
| 5 | Rendering | Markdown → DOCX | planned |
| 6 | LLMOps & CI | Answer evaluation, GitHub Actions, README | planned |
| 7 | Extension (optional) | Claude vs. local model; B2 | planned |

## Open questions

- **OCR / extraction tool** — candidates: OCRmyPDF + Tesseract (`deu`), Docling,
  Marker, a small local vision-language model. Decided by measurement in Phase 2.
- Is the book PDF a pure scan or does it have a text layer?
- Sheet details: font, size, line spacing, one task per page?
- Mechanism for the private content directory (ADR 0002 is *Proposed*).
- Which B2 exam (Goethe, telc, ÖSD)?
