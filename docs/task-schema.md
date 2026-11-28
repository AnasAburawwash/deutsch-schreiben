# Task schema

Every writing task is stored as one Markdown file with YAML front matter.
The front matter is produced by the intake pipeline (Phase 2) and checked by the
owner before an answer is generated. The body holds the task text, the plan and
the model answer.

The example below is **self-written** (not taken from licensed material).

```markdown
---
id: 2026-0001
exam: DTZ                       # DTZ | Goethe-A2 | telc-B1 | unknown
level: B1                       # target level of the answer
part: Schreiben
task_label: A                   # A | B | null (single task)
text_type: new                  # new | reply
register: formell               # formell | halbformell | informell
recipient: "Hausverwaltung Meier"
situation: >
  In Ihrer Wohnung funktioniert seit drei Tagen die Heizung nicht.
  Sie schreiben eine E-Mail an die Hausverwaltung.
points:
  - Grund für Ihr Schreiben
  - seit wann das Problem besteht
  - Bitte um Reparatur
  - wann Sie zu Hause sind
points_required: 4              # DTZ: all 4; other formats e.g. 3 of 4
target_words: null              # DTZ: null ("möglichst viel"); other formats e.g. 40
format_note: null               # set when the task deviates from the DTZ format
topic: [Wohnen]
source:
  source_id: example            # id from private/sources.yaml
  file: null
  page: null
  sha256: null
annotations: []                 # e.g. handwriting, occlusion — informational
near_duplicate_of: null         # id of a very similar task, if any
status: draft                   # draft → reviewed (only the owner sets reviewed)
---

## Aufgabe
(task text as printed)

## Plan
(step 1 of generation: notes per Leitpunkt, register, Anrede/Gruß)

## Musterantwort
(step 2 of generation)
```

## Field rules

| Field | Rule |
|---|---|
| `exam` | Detected from layout and wording. Unknown formats are `unknown`, never forced to `DTZ`. |
| `points` | Exactly as printed (wording, punctuation, question marks), in reading order. Bullets, boxes or sticky-note graphics are all mapped to this list. |
| `points_required` | 4 for DTZ. A different value always comes with a `format_note`. |
| `target_words` | Only when the task states a length. |
| `format_note` | Free text, shown on the practice sheet. Example: *"Not DTZ format: choose 3 of 4 points, ~40 words. Answered with the DTZ approach."* |
| `register` | From the recipient: authority/company/teacher → `formell`; colleagues/neighbours → `halbformell`; friends/classmates → `informell`. |
| `annotations` | Handwriting, underlines, circles, occlusion (fingers), page curvature. Never copied into the task text. |
| `near_duplicate_of` | Set by the duplicate check; the task is kept. |

## Validation (automatic, Phase 2)

- `points` is not empty and matches `points_required` rules
- `recipient` and `register` are set
- No exercise instructions left in `situation` (e.g. "Lesen Sie … und markieren Sie …")
- References to other exercises (e.g. "E-Mail 2 in Aufgabe 2a") → flagged
- Failure → task stays `draft` with a list of problems for the owner
