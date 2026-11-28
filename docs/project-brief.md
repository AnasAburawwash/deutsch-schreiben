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
- Exam: DTZ – Deutsch-Test für Zuwanderer (A2–B1), part *Schreiben*
- Input: scanned PDFs, phone photos and digital PDFs of tasks — mainly course
  material provided by the teacher; one task per image or a full page
- Output: one `.docx` per task (or a combined set), ready to print

**Later**
- Native support for other task formats (e.g. "choose 3 of 4 points, ~40 words")
- B2 exams (exam to be chosen) via a second skill and configuration
- Comparison of Claude with a local model for answer quality

**Out of scope**
- Speaking, listening and reading parts of the exam
- Automatic correction of handwritten practice

## Sources

Full inventory with checksums: `private/sources.yaml` (private, see ADR 0002).
Authority levels: [ADR 0004](adr/0004-source-authority-levels.md).

| Level | Source | Content | Use |
|---|---|---|---|
| 1 Official | telc DTZ mock test (online, doc `5010-B00-020101`) | Bewertungskriterien (digital), Übungstest 3 (digital) | **Binding** rubric and task format |
| 2 Publisher | telc *Prüfungstraining DTZ*, 2nd ed. 2024 (ISBN 978-3-946447-37-5) | Unit 10 *Schreiben* (pp. 76–87), scored examples (p. 146), Übungstests 1–2 | Technique, Redemittel, Beispieltexte, calibration set, tasks |
| 3 Course material | Teacher-provided copies (origin unknown) | Task photos | Tasks, OCR test set |
| 3 Third party | e.g. deutsch-pruefung.de guide (telc Deutsch B1, not DTZ) | Redemittel ideas, common-mistake list | Ideas only — **never for grading** |

When sources contradict each other, the higher level wins.

### What is used from unit 10

| Use | Content | Goes into |
|---|---|---|
| Exam technique | "So geht's" / "Nicht vergessen!" boxes: choose quickly, one sentence per Leitpunkt at least, write as much as possible, own coherent text | Skill rules |
| Letter structure | Anrede → Grund → Bitte/Anliegen → Gruß → Absender (p. 81) | Answer template, automatic format check |
| Redemittel | Invitation/apology (p. 80), indirect questions (p. 83), connectors (p. 78) | Phrase library (criterion II) |
| Register | *Perspektivwechsel* (p. 82): who writes to whom → du/Sie, formal/semi-formal | Register rule |
| Calibration set | *Schreibleistung 1* (13 P., A2) and *2* (17 P., B1) with official scoring (pp. 84–85, 146) | LLM-as-judge calibration |
| Practice tasks | pp. 80–83, 86, 87 | Additional test tasks |
| Vocabulary (low priority) | pp. 76–78, topic children/school | Topic tags only |

*Schreibleistung 1/2* are learner texts **with deliberate errors**: never used as
style examples, only for calibration.

## Requirements for model answers

- Exactly at **B1 level**, matching the technique and Redemittel of the book —
  not native-level German.
- Meet the official **Bewertungskriterien** (criteria I–IV).
- Cover **every Leitpunkt** with at least one sentence.
- Correct register and letter format for the recipient.
- Generated in **two steps**: (1) plan — notes per Leitpunkt, register, recipient;
  (2) text from the plan. The plan is stored and checked.

## Pipeline (target)

```
input (photo / scanned PDF / digital PDF)
  1. detect type per page ── digital PDF → extract text directly (no OCR)
  2. scan / photo → preprocess (deskew, crop, contrast)
  3. OCR (tool chosen in Phase 2; existing OCR layers are not trusted)
  4. split into tasks (one image → 1 task, page with A and B → 2 tasks)
  5. structure → task schema (docs/task-schema.md)
  6. validate (points count, recipient, register; format deviations noted)
  7. duplicate check against existing tasks (embedding similarity → mark, not delete)
  → task.md (status: draft) → owner checks transcription
  8. answer generation (plan → text) → automatic checks → owner review
  9. build_docx.py renders reviewed tasks only
```

Every step is cached with DVC: unchanged inputs are never processed again
([ADR 0003](adr/0003-data-versioning-with-dvc.md)).

**Non-DTZ formats** (e.g. "choose 3 of 4 points, ~40 words") are processed with the
DTZ approach for now, with a visible `format_note` in the task file and on the sheet.

## Agreed decisions

| Topic | Decision | Record |
|---|---|---|
| Tooling | Claude Code as the agent, local Python scripts | — |
| Environment | WSL2 Ubuntu, repo in Linux filesystem, uv, Docker Desktop, VS Code WSL | [ADR 0001](adr/0001-development-environment.md) |
| Licensed content | Public code repo, private content repo | [ADR 0002](adr/0002-public-private-content-split.md) (Proposed) |
| Data versioning | DVC, local remote on USB drive | [ADR 0003](adr/0003-data-versioning-with-dvc.md) |
| Source authority | Official > publisher > course material / third party | [ADR 0004](adr/0004-source-authority-levels.md) |
| Rubric | From the digital telc PDF; checked by hand | — (Phase 3) |
| Generation | Two steps: plan → text | — (Phase 4) |
| Sheet layout | Task in black, answer in light gray | — (Phase 5) |
| Review | Automatic checks + human gate via `status` field | — (Phase 4) |
| Language | Docs/code in English, exam content in German | — |
| Tracking | GitHub Projects board, issues, milestones per phase | — |

## Phases

| # | Phase | Content | Status |
|---|---|---|---|
| 1 | Foundation | Environment, repos, ADRs 0001–0004, source inventory, task schema, docs | in progress |
| 2 | Extraction | Intake step; benchmark: classical OCR pipeline vs. vision model, measured on schema fields; test set = book pages + teacher photos (by difficulty) → ADR | planned |
| 3 | Knowledge | Unit 10 → curated references; Bewertungskriterien → `rubric.yaml` | planned |
| 4 | Generation & review | Skill (plan → text), slash command, rubric-based checks, review gate; first run on Übungstest and teacher tasks | planned |
| 5 | Rendering | Markdown → DOCX | planned |
| 6 | LLMOps & CI | Judge calibration on *Schreibleistung 1/2*, answer evaluation, GitHub Actions, README | planned |
| 7 | Extension (optional) | Other task formats; Claude vs. local model; B2 | planned |

## Open questions

- OCR / extraction approach — decided by measurement in Phase 2. Candidates:
  Adobe Scan layer (baseline), Tesseract (`deu`), Docling, Marker, small local VLM.
- Location of `dvc.yaml` (public code repo vs. private content repo) — Phase 2.
- Exact title / URL of the official telc document `5010-B00-020101`.
- Book page of Übungstest 2.
- Sheet details: font, size, line spacing, one task per page?
- Mechanism for the private content directory (ADR 0002 is *Proposed*).
- Which B2 exam (Goethe, telc, ÖSD)?
