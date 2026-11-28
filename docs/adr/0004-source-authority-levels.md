# 0004. Source authority levels

- **Status:** Accepted
- **Date:** 2026-11-28
- **Deciders:** Anas Abdulhkim

## Context

Knowledge for answer generation and grading comes from sources of different
reliability:

- official telc material for the DTZ (assessment criteria, mock test),
- a telc exam-preparation book,
- copies of course material from a teacher (origin often unknown),
- third-party websites, e.g. a guide on telc Deutsch B1 (*Zertifikat Deutsch*).

These sources can contradict each other. The third-party guide describes a
**different exam** with a different scoring scheme (telc Deutsch B1: criteria
graded A/B/C with point weights; DTZ: criterion I scored 0–5 by Leitpunkte covered,
criteria II–IV described per level B1/A2/A1, result decides A2 or B1). Using it for
grading would calibrate the judge against the wrong exam.

## Decision drivers

- Grading must follow the official DTZ criteria
- Traceability: every rule should point to its source
- Useful ideas from weaker sources should not be lost

## Decision

Every source in `private/sources.yaml` gets an authority level:

| Level | Kind | Allowed use |
|---|---|---|
| 1 | Official exam provider material | Binding: rubric, task format, scoring |
| 2 | Publisher's exam-preparation material | Technique, Redemittel, model texts, scored examples |
| 3 | Course material of unknown origin; third-party guides | Tasks (course material); ideas, extra Redemittel, error checklists (third party). **Never for grading.** |

Rules:

1. When sources contradict each other, the **higher level wins**.
2. Rubric and scoring come only from level 1 (and level-2 scored examples for calibration).
3. Third-party content is never copied; ideas are rewritten and the source is recorded.

## Consequences

- Positive: grading is anchored to the official exam; contradictions are resolved
  by a documented rule; the reason for ignoring third-party scoring is recorded.
- Negative: level-3 ideas need rewriting and checking before use.
- Note: third-party "missing Betreff" advice applies to telc Deutsch B1; DTZ tasks
  require Anrede and Gruß, so Betreff stays optional here.
