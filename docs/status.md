# Project status

*Last updated: 2026-11-29 — update at the end of every thread.*

## Current phase

**Phase 1 — Foundation** (≈ 80 %). Next thread: **GitHub & board**.

## Done

### Environment
- WSL2 Ubuntu 24.04; GPU visible in WSL and in Docker (`nvidia/cuda:12.8.0` test)
- uv 0.13.10, Docker 29.9.3 / Compose v5.7.1, git 2.43 (noreply email), VS Code via WSL
- Baseline recorded in [environment.md](environment.md); steps in [setup.md](setup.md)

### Public repo `~/projects/deutsch-schreiben`
- Docs: README, CLAUDE.md, project brief, task schema, ADRs 0001–0004
- `.pre-commit-config.yaml` (hooks pinned to v6.0.0) + guard
  `scripts/hooks/check_no_licensed_content.py` — leak test passed
- `.gitignore` excludes `private/`

### Private repo `~/projects/deutsch-schreiben/private`
- Own git repo, invisible to the public repo
- DVC with remote `usb` → `/mnt/d/dvc-storage/deutsch-schreiben-private` (USB drive `D:`)
- Tracked: `sources/telc-dtz-pt-2024`, `sources/telc-dtz-uebungstest`,
  `sources/course-material` (12 files, checksums verified)
- `sources.yaml` (inventory) and `ground-truth/course-material/*.yaml` (4 teacher photos)
- Restore tests from cache and from USB passed — see
  [verification/2026-11-29-dvc-setup.md](verification/2026-11-29-dvc-setup.md)

### Cleanup
- Licensed copies removed from the Windows handoff folder, from Adobe Scan cloud,
  and from Claude's workspace

### Claude project
- Project "deutsch-schreiben" with instructions; handoff folder linked as context

## Next steps

| # | Step | Thread |
|---|---|---|
| 1 | Install/auth `gh`; create public `deutsch-schreiben` and private `deutsch-schreiben-private`; first push of both | GitHub & board |
| 2 | ADR 0002 → Accepted (after the private repo is on GitHub) | GitHub & board |
| 3 | Add the public GitHub repo to the Claude project context | GitHub & board |
| 4 | GitHub Projects board: milestones per phase, issues for open tasks, done work as closed issues | GitHub & board |
| 5 | Install Claude Code in WSL; first session with CLAUDE.md | Claude Code in WSL |

## Open items

- **Owner:** verify the 4 ground-truth YAMLs against the photos (`verified_by_owner: false`) — before Phase 2
- Exact title / URL of the official telc document `5010-B00-020101`
- Open questions of later phases: see [project-brief.md](project-brief.md)

## Known quirks

- **Handoff workflow:** Claude writes to `C:\Projects\deutsch-schreiben`; the owner copies
  single files into the repo. **Never `cp -r` the whole handoff folder** — it could overwrite
  newer repo files (e.g. `private/`).
- Files sent through chat or handoff may be **re-encoded** (images): compute checksums
  only from the stored file.
- Claude cannot write `.pre-commit-config.yaml` (blocked by the tool) — the owner edits it.
- USB drive not visible in WSL: `sudo mkdir -p /mnt/d && sudo mount -t drvfs D: /mnt/d`
- `rm` on `/mnt/c/...` is permanent (no Recycle Bin).
