# Verification record — DVC pipeline behaviour for ADR 0006

- **Date:** 2026-11-29
- **Performed by:** Claude Code (commands and procedure), reviewed by Anas Abdulhkim
- **Environment:** DVC 3.67.1 (`uv tool install dvc`), Python 3.11.15 (system), git 2.43.0;
  see [environment.md](../environment.md)
- **Related:** [ADR 0006](../adr/0006-pipeline-location-and-benchmark-reruns.md),
  [ADR 0003](../adr/0003-data-versioning-with-dvc.md)

All tests ran in a throw-away scratch directory, **not** in `private/` and not in this
repo. No real data was used: the "pages" were one-line text files.

## Test setup

```
<scratch>/dvc-test/
└── outer/                      plays the public repo
    ├── src/stage.py            dummy stage code
    ├── src/ocr.py              mock OCR with a content-addressed per-page store
    ├── params.yaml             metrics: {metric_version, weight_points}, other: {unrelated}
    └── inner/                  plays private/: own `git init` + `dvc init`
        ├── pages/p1.txt, p2.txt
        ├── params.yaml         candidates: {tess: {setting: psm4}, vlm: {setting: t0}}
        └── dvc.yaml
```

`inner/dvc.yaml` (abridged):

```yaml
stages:
  t1_file_dep:
    cmd: python3 ../src/stage.py t1.txt
    deps: [../src/stage.py]
    outs: [t1.txt]
  t2_dir_dep:
    cmd: echo ok > t2.txt
    deps: [../src]
    outs: [t2.txt]
  t3_outer_params:
    cmd: echo ok > t3.txt
    params:
      - ../params.yaml:
          - metrics
    outs: [t3.txt]
  ocr:
    foreach: ${candidates}
    do:
      cmd: python3 ../src/ocr.py ${key} pages runs/ocr/${key} ${item.setting}
      deps: [pages, ../src/ocr.py]
      params:
        - candidates.${key}
      outs:
        - runs/ocr/${key}:
            persist: true
```

`ocr.py` computes `key = sha256(page bytes + candidate + setting)`, skips pages whose
`<key>.json` already exists (prints `cached`), otherwise writes it (prints `COMPUTE`), and
writes `index.json` (page → key).

Note: a flow-style list such as `params: [candidates.${key}]` is rejected by the YAML
parser (`{` inside `[...]`). Use the block style shown above.

## Results

| # | Question | Result |
|---|---|---|
| T1 | File dep outside the repo (`../src/stage.py`) | ✅ Accepted without warning. `dvc.lock` stores the **relative** path `../src/stage.py` with its md5. Editing the file → `dvc status` reports `modified`, `dvc repro` re-runs the stage. |
| T2 | Directory dep outside the repo (`../src`) | ⚠️ Accepted and tracked, but **`__pycache__/*.pyc` files count**: adding only a `.pyc` file marks the stage as changed. `inner/.dvcignore` does **not** apply to paths outside the repo. |
| T3 | Params from a file outside the repo (`../params.yaml: [metrics]`) | ✅ Changing `other.unrelated` → stage not listed. Changing `metrics.weight_points` → `changed deps: ../params.yaml: modified: metrics`. |
| T4 | `foreach` over a params dict, per-item `params: candidates.${key}` | ✅ Changing only `candidates.vlm` → only `ocr@vlm` re-runs; `Stage 'ocr@tess' didn't change, skipping`. |
| T5 | `persist: true` per-page store, add one page | ✅ Both `ocr@*` stages re-run (the `pages` dep changed), but only the new page is computed: `cached p1.txt`, `cached p2.txt`, `COMPUTE p3.txt`. |
| T5b | Stale entries | ⚠️ After the `vlm` setting changed (T4), `runs/ocr/vlm/` holds 5 result files for 3 pages: 2 stale ones from the old setting stay. Only `index.json` tells which are current. |
| T5c | `dvc repro --force` on a persisted stage | ℹ️ The stage runs, but the store is **not** cleared: all three pages print `cached`. A real re-computation needs a changed cache key or a deleted store. |
| T6 | Nested repos (`outer/` with its own `git init` + `dvc init`) | ✅ `dvc dag` and `dvc status` in `outer/` show only the outer stage, **with or without** `inner/` in `outer/.dvcignore`. `inner/` keeps working on its own. |

Raw output was read in the session; the lines quoted above are verbatim.

## Conclusions for ADR 0006

- The private `dvc.yaml` can depend directly on public code (`../src/...`) and on the
  public `params.yaml` (`../params.yaml:metrics`). The `code_version` stage is
  not needed for that; it stays only as the fallback for T2.
- Folder deps on code also count `__pycache__` (T2). **Chosen mitigation:** stage
  commands are prefixed with `PYTHONDONTWRITEBYTECODE=1`, so stage runs write no
  bytecode into `src/`. The `code_version` stage is the documented fallback.
  *Not tested yet* — to be checked when the first real stage exists.
- `foreach` + `persist: true` + a content-addressed key gives per-page caching
  inside DVC (T4, T5). Stale entries and `--force` behaviour (T5b, T5c) are known limits.
- A public `dvc init` at the repo root does not interfere with `private/` (T6). Listing
  `private/` in the public `.dvcignore` is still added as an explicit safety measure.
