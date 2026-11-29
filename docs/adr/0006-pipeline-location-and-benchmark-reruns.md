# 0006. Pipeline location and re-runnable benchmark design

- **Status:** Proposed
- **Date:** 2026-11-29
- **Deciders:** Anas Abdulhkim

## Context

Phase 2 adds the intake pipeline (detect → … → validate) and an OCR benchmark that
compares extraction candidates on the task-schema fields. Both run as DVC pipelines
([ADR 0003](0003-data-versioning-with-dvc.md)), which left open where `dvc.yaml` lives.

Constraints:

- Licensed pages exist only in the private repo and on the USB remote
  ([ADR 0002](0002-public-private-content-split.md)). File names, checksums and task text
  from them must not reach the public history.
- The public repo must run end-to-end on `examples/` (portfolio, CI).
- Claude Code reads what it processes and sends it to the model API
  ([ADR 0005](0005-claude-code-in-wsl-permissions.md)). ADR 0005 covers *read permissions*;
  it does not say who runs code on private data. This ADR adds that rule.
- The benchmark must be **re-runnable at any time**: adding one ground-truth file and
  running `dvc repro` must redo only what is needed, and runs must stay comparable
  over time.

## Decision drivers

- No private data in the public repo, and no private data processed by the agent
- One code base, the same commands publicly and privately
- Expensive work (OCR, GPU models) done once per page and setting
- Metric definitions fixed before the first run; changes visible and deliberate
- Reports comparable across runs; aggregate reports safe for the agent to read

## Options considered

### Where `dvc.yaml` lives

**A — Only in the public repo, with stages pointing into `private/`**
- Pros: one pipeline file.
- Cons: the public `dvc.lock` would record private file names and checksums. Every
  private run would change public files, and CI could not run it.

**B — Only in the private repo**
- Pros: no risk to the public repo.
- Cons: nothing runnable in public; no CI; the portfolio shows no pipeline.

**C — Both: real pipeline in `private/`, small public pipeline on `examples/`** *(chosen)*
- Pros: the same CLI stages run on both sides. The public pipeline demonstrates and tests
  the stages, and private paths and lock files stay private.
- Cons: two `dvc.yaml` files can drift apart.

### How OCR is cached per page

**1 — One plain stage per candidate**
- Cons: DVC re-runs a stage as a whole. Adding one page re-runs OCR on every page.

**2 — Generated matrix: one stage per page × candidate**
- Pros: caching entirely by DVC; every page visible in `dvc dag`.
- Cons: the page list must sit in params before `dvc.yaml` is parsed, so discovery needs
  a separate generator step before `dvc repro`, and there would be about 100 stages. Kept
  as an option if option 3 shows problems.

**3 — `foreach` over candidates, persisted content-addressed store per stage** *(chosen)*
- DVC decides *which stage* runs (inputs, code or params changed); the stage's own
  cache key decides *which pages* are computed. This reuses option A of ADR 0003
  ("own manifest") only inside a DVC stage.
- Pros: discovery stays automatic; one stage per candidate; per-page caching verified
  (see Evidence).
- Cons: the per-page cache is our code, not DVC's. Stale entries remain (see Consequences).

### How the private pipeline tracks public code and parameters

**a — Direct deps on `../src/...` and `../params.yaml`** *(chosen)*: tested, DVC accepts
both and stores relative paths in `dvc.lock`.
**b — Fallback:** a `code_version` stage with `always_changed: true` that writes a hash of
the code. Documented fallback in case the `__pycache__` mitigation (section 3) is not enough.

## Decision

### 1. Location

Option C. All logic lives in the package `src/deutsch_schreiben` behind one CLI (`ds`).
Stage commands are one-liners, e.g.
`PYTHONDONTWRITEBYTECODE=1 uv run --project .. ds ocr --candidate ${key} --pages runs/pages --out runs/ocr/${key}`.
Stage names and CLI arguments are identical in both pipelines. The public `dvc.yaml` is
the reference, and the private one differs only in paths and candidates.

| | Public repo (root) | Private repo (`private/`) |
|---|---|---|
| Inputs | `examples/` (self-written tasks, synthetic tier) | `sources/`, `ground-truth/` |
| `params.yaml` | `metrics` (incl. normalization), public `candidates` | private `candidates`, test-set paths; **metrics from `../params.yaml:metrics`** |
| Outputs | `runs/examples/` (git-ignored, reproducible, no remote) | `runs/` (owner only), `reports/benchmark/` (aggregates) |
| Who runs it | Claude Code and CI | **only the owner**, in their own terminal |

The public repo gets `dvc init` when its first stage exists (not in this ADR's change),
with `private/` and `sources/` listed in its `.dvcignore` as an explicit safeguard.
Public folder names must avoid the names the pre-commit guard blocks (`ground-truth`,
`sources`, `extracted`, `curated`, `*private*`), e.g. `examples/benchmark/truth/`.

### 2. Who runs what (private-data rule)

- Claude Code develops and tests **only against `examples/`**: pytest and `dvc repro`
  of the public pipeline.
- Claude Code never runs pipeline or benchmark code on `private/sources/`. The owner
  runs `cd private && dvc repro`.
- Claude Code may read the aggregate reports in `private/reports/benchmark/` afterwards.
  They contain ids and numbers, never task text. Per-item outputs (`private/runs/`,
  including OCR text and diffs) are for the owner only.
- **No cloud OCR or cloud vision candidates.** All candidates run locally. The
  existing Adobe Scan text layer is read as a baseline, and nothing new is uploaded.

### 3. Stages

Same names in both pipelines:

```
testset → render (+ extract_text for digital PDFs) → ocr@<candidate>
        → structure@<candidate> → score@<candidate> → report
```

VLM candidates that produce the task schema directly do so in their `ocr` stage and skip
`structure`. Stage details belong to the intake and benchmark design docs; the caching
rules are:

| Stage | Depends on | Output | Re-runs when |
|---|---|---|---|
| `testset` | truth folders | `testset.json`: page identities, tier, source reference, list of skipped (unverified) files, test-set hash | any truth file changes (cheap) |
| `render` | `testset.json`, source files, `params: render` | per-page images + index, `persist: true`, keyed by source sha256 + page + renderer version + settings | pages added/removed, settings changed |
| `ocr@<c>` | page index, engine code, `params: candidates.<c>` | `runs/ocr/<c>/`, `persist: true`, one JSON per page + `index.json` | pages added/removed, code or this candidate's settings changed; **only new keys are computed** |
| `structure@<c>` | OCR index, structuring code | per-page structured tasks (persisted store if expensive) | as above |
| `score@<c>` | `testset.json`, truth files, structured output, `params: metrics` | aggregate scores (input to `report`); per-item details in `runs/score/<c>/` (owner only) | anything above changed: **always scores the full test set** |
| `report` | all scores | `latest.json`, `latest.md`, history entry | any score changed |

`testset.json` only lists which pages are in the set (identity, not text). Editing
ground-truth text therefore re-runs scoring, but OCR only re-runs when a page is added
or removed.

Per-item score details (which field was wrong, diffs) are written to
`runs/score/<candidate>/`. That folder is for the owner only and is covered by the deny
rule `Read(./private/runs/**)`. `reports/benchmark/` holds aggregates only.

**Per-page cache key:**
`sha256(image bytes ‖ engine ‖ engine_version ‖ canonical-JSON(preprocess + settings) ‖ cache_salt)`.
The engine adapter reports its version (package version, `tesseract --version`, or
model revision). A deliberate full re-OCR means changing `cache_salt` or deleting the
candidate folder. `dvc repro --force` does **not** clear a persisted store.

**Code dependencies:** each stage depends on the subpackage folder it uses (e.g.
`../src/deutsch_schreiben/ocr/`) and on `../uv.lock` (library versions). Python
`__pycache__` files inside those folders would count as changes (verified, T2).
Mitigation: every stage command starts with `PYTHONDONTWRITEBYTECODE=1`, so stage runs
do not write `__pycache__` into `src/` and do not trigger re-runs. The prefix covers only
stage runs: pytest or an editor importing `src/` can still write `__pycache__` unless
the variable is set for them too. The `code_version` stage (option b) is the documented
fallback.

### 4. Test-set discovery

The test set is discovered, not hard-coded. Every truth file under the configured
folders is read. Files with `verified_by_owner: true` are included, and all others are
skipped and listed in the report. **Minimum discovery contract** per truth file:

- a format version
- `verified_by_owner`
- `tier`: `T0` | `T1` | `T2` | `T3` | `synthetic`
- source reference: `source_id` (from `sources.yaml`), file, page, sha256

The full ground-truth format (page → tasks grouping, fields per task) is documented in
`docs/benchmark/ocr-benchmark.md`. The existing truth files do not have all of these
fields yet. Their migration is proposed there and is applied only with the owner's approval.

### 5. Versioned metrics

`params.yaml` → `metrics` holds `metric_version`, the weights, the normalization settings
and the usability threshold. It is fixed **before the first run**. The code has a
registry `metric_version → sha256(canonical metrics section)`. If the section changes
without a new version and registry entry, the `score` stage fails. A change to the
metric is therefore always a deliberate, visible commit. The private pipeline reads the
same section from `../params.yaml`, so there is only one definition.

### 6. Reports

Every `report` run writes:

- `reports/benchmark/latest.json` and `latest.md`, declared as DVC `metrics`, so
  `dvc metrics show` / `dvc metrics diff` compare runs across commits;
- a history entry `reports/benchmark/runs/<date>-<testset-hash>.{json,md}` (`persist: true`).

Content: date, test-set hash, item count per tier, skipped unverified files, per
candidate the engine and engine version plus a settings hash, `metric_version` and
metric hash, public and private git SHA plus dirty flag, DVC version, GPU. Item ids are
truth-file ids, never task text.

## Consequences

- Positive: the public repo shows and tests the full pipeline. Private runs never touch
  the public history, and adding a ground-truth file re-OCRs only new pages.
- Positive: metric changes cannot slip in silently, and every report carries what is
  needed to compare it with older runs.
- Negative: two `dvc.yaml` files to keep in sync (mitigated by the thin CLI stages).
- Negative: private results depend on the state of the public checkout. The report
  records the public git SHA and dirty flag for that reason.
- **Known limitation — stale cache entries:** a persisted per-page store keeps entries
  from old settings or removed pages (verified, T5b). The current `index.json` is the
  only source of truth: scoring uses only entries listed there. A cleanup command
  (`ds cache prune`) is a later task.
- **Known limitation:** the per-page cache logic is our code, so it needs its own tests.
  Each test checks one property: same input + same settings gives a hit, and any key part
  changed gives a miss.

Follow-up work:

- **Owner, before deliverable 2:** handle the top-level `sources/` folder in the public
  working tree, which holds licensed files outside `private/`. Compare checksums, then
  move the files into `private/sources/` (with `dvc add`) or delete them, and add the
  deny rule `Read(./sources/**)`.
- **Owner:** add the deny rule `Read(./private/runs/**)` to `.claude/settings.json`, so
  per-item outputs stay unread while `private/reports/` stays readable.
- **Phase 6, portfolio results:** benchmark results reach the public repo **only through
  a deliberate export step**. It carries aggregates only, with anonymised item ids (ids
  and file names can reveal source names). Private reports are never copied into the
  public repo.
- Ground-truth format migration: proposed in `docs/benchmark/ocr-benchmark.md`.
- Mirror the private-data rule (section 2) in `CLAUDE.md`.

## Evidence / links

- DVC behaviour tests (outside deps, outside params, `foreach`, `persist`, nested repos):
  [verification/2026-11-29-dvc-pipeline-tests.md](../verification/2026-11-29-dvc-pipeline-tests.md),
  DVC 3.67.1.
- Issues: #22 (location of `dvc.yaml`), #18 (benchmark).
