# Project status

*Last updated: 2026-11-29 — update at the end of every thread.*

## Current phase

**Phase 1 — Foundation** (done except the open items below). Next: **Phase 2 — Extraction**.

## Done

### Environment
- WSL2 Ubuntu 24.04; GPU visible in WSL and in Docker (`nvidia/cuda:12.8.0` test)
- uv 0.13.10, Docker 29.9.3 / Compose v5.7.1, git 2.43 (noreply email), VS Code via WSL
- Baseline recorded in [environment.md](environment.md); steps in [setup.md](setup.md)

### Public repo `~/projects/deutsch-schreiben`
- Docs: README, CLAUDE.md, project brief, task schema, ADRs 0001–0005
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

### GitHub
- `gh` installed and authenticated in WSL (HTTPS, git credential helper, `project` scope)
- Public repo [`AnasAburawwash/deutsch-schreiben`](https://github.com/AnasAburawwash/deutsch-schreiben),
  MIT license; private repo `AnasAburawwash/deutsch-schreiben-private` (visibility checked)
- Pre-push checks passed: guard on all files, no private paths in the public history,
  private repo tracks only pointers, inventory and ground-truth YAMLs
- ADR 0002 **Accepted** (scope of the private repo clarified; ADR 0003 not changed)
- Projects board (private, user-level) with 7 milestones, 4 labels, 38 issues
  (9 closed for finished work). Created by `scripts/github/bootstrap.py` from
  `scripts/github/backlog.yaml`; re-runnable, existing items are skipped

### Claude project
- Project "deutsch-schreiben" with instructions; handoff folder linked as context
- Public GitHub repo (`main`) synced as a source of the Claude project

### Claude Code
- Claude Code 2.1.332 in WSL (native installer, `stable` channel); VS Code extension in WSL
- `.claude/settings.json` (permission rules) and a private-content/guard section in
  `CLAUDE.md`, committed in `544966b`
- Verified: Read of a dummy file in `private/sources/` is refused; the guard blocks a
  staged PDF. Not tested: whether a shell command can read a denied path
- Decisions and limits: [ADR 0005](adr/0005-claude-code-in-wsl-permissions.md) (Proposed)
- Steps: [setup.md](setup.md), section 8

## Next steps

| # | Step | Thread |
|---|---|---|
| 1 | Review and accept ADR 0005; follow-ups listed there (shell read test, sandbox/hook, version in `environment.md`) | owner |
| 2 | Phase 2 — Extraction: start with sample tasks in `examples/` and the OCR benchmark | next |

Tracking now lives on the GitHub board; this table only shows the next few steps.

## Open items

- **Owner:** verify the 4 ground-truth YAMLs against the photos (`verified_by_owner: false`) — before Phase 2 (GitHub issue)
- Exact title / URL of the official telc document `5010-B00-020101` (GitHub issue)
- Open questions of later phases: see [project-brief.md](project-brief.md)

## Known quirks

- **GitHub:** the `gh` token lives in `~/.config/gh/`, never in a repo. The repo is public, so
  issues, milestones and labels are public; the board itself is private. Keep issue text
  generic (no licensed content).
- **Private repo scope:** the USB drive holds the only copy of the raw licensed files (DVC remote).

- **Handoff workflow (fallback only):** repo changes are made by Claude Code in WSL. Files
  made in claude.ai chats still arrive in `C:\Projects\deutsch-schreiben`; the owner copies
  single files into the repo. **Never `cp -r` the whole handoff folder** — it could overwrite
  newer repo files (e.g. `private/`). No licensed content in that folder.
- Files sent through chat or handoff may be **re-encoded** (images): compute checksums
  only from the stored file.
- **Claude Code is stage-only:** it may not commit or push, and may not edit
  `.pre-commit-config.yaml`, `scripts/hooks/` or `.claude/` (deny rules) — the owner does.
- USB drive not visible in WSL: `sudo mkdir -p /mnt/d && sudo mount -t drvfs D: /mnt/d`
- `rm` on `/mnt/c/...` is permanent (no Recycle Bin).
