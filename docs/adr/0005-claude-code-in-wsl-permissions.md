# 0005. Claude Code in WSL: permissions and private-content handling

- **Status:** Proposed
- **Date:** 2026-11-29
- **Deciders:** Anas Abdulhkim

## Context

Until now Claude worked in the claude.ai app and could not reach the repository
inside WSL ([ADR 0001](0001-development-environment.md)). Files were handed over
through a Windows folder and copied into the repo by the owner. With Claude Code
running inside WSL, the agent works directly in `~/projects/deutsch-schreiben`
and can therefore also see `private/`: a separate git repository with DVC
([ADR 0002](0002-public-private-content-split.md),
[ADR 0003](0003-data-versioning-with-dvc.md)) that holds licensed material.
Two risks follow:

- Everything the agent reads is sent to the model API. Raw scans, photos and
  PDFs must never leave the machine that way.
- The agent can run `git`, `dvc` and `rm`. The USB drive holds the only copy of
  the raw files, and the pre-commit guard is the last safety net before a
  licensed file reaches the public history.

## Decision drivers

- Never publish or transmit licensed content, including by accident
- Keep the owner in control of commits (portfolio project, learning project)
- Reproducible and reviewable configuration, not hidden local state
- Little friction for normal work; strict limits only where the damage is permanent
- Controlled tool versions (ADR 0001), as far as an auto-updating CLI allows

## Options considered

### Where the agent runs
- **Handoff only** (status quo) — no extra risk; but manual copying, the agent
  cannot run tests or the guard, and a wrong `cp -r` can overwrite `private/`.
- **Claude Code in WSL** *(chosen)* — direct edits, can run `uv`, `pre-commit`
  and `git status`; needs explicit rules for `private/`.

### Access to `private/`
- **Read everything** — simplest; sends raw scans to the API.
- **Deny raw scans, allow curated text** *(chosen)* — the later skill needs
  ground-truth transcriptions and the inventory; scans stay local.
- **Deny all of `private/`** — safest; blocks Phase 2 work that needs the text.

### Git autonomy
- **Agent commits and pushes** — fastest; weakens the human review gate.
- **Agent commits locally, owner pushes** — a middle way.
- **Stage only, owner commits** *(chosen)* — matches the current workflow; the
  guard then always runs in the owner's own terminal.

### Enforcement
- **Permission rules plus `CLAUDE.md`** *(chosen)* — committed in
  `.claude/settings.json`, reviewable, no extra tooling.
- **Sandbox or a hook that runs before each tool call** — a harder barrier;
  more setup. Deferred, see follow-up.

### Updates
- **`stable` channel** *(chosen)* — follows the stable release stream; fewer
  surprises than `latest`.
- **`latest`** — newest features, more churn.
- **Pinned version** — fully reproducible, but the native installer updates
  itself in the background, so pinning needs extra care.

## Decision

Run Claude Code inside WSL on the `stable` channel, and constrain it with
committed permission rules (`.claude/settings.json`) and a section in
`CLAUDE.md`:

- deny reads of raw scans (`private/sources/`), the DVC cache, the USB remote,
  the `gh` token and `.env` files; curated text in `private/` may be read;
- deny edits to `.pre-commit-config.yaml`, `scripts/hooks/` and `.claude/`;
- deny `git commit`, `git push` (both repos), changes to the hooks path, and
  `dvc gc`, `dvc remove`, `dvc destroy`;
- ask before `git add` and `rm`; allow read-only git, `pre-commit run`, `uv run`.

The agent stages changes; the owner reviews, commits and pushes.

## Consequences

- Positive: direct edits and local checks; no copy step; the guard and the
  deny rules are versioned and visible in the portfolio.
- Positive: the handoff folder is no longer the default path (see below).
- Negative: curated text from `private/` is sent to the API when the agent
  reads it. The owner accepts this for transcriptions and the inventory only.
- Negative: permission rules limit the agent's built-in tools. Whether a
  shell command can still read a denied path was **not tested**; `CLAUDE.md`
  therefore also forbids working around a block. Treat the rules as a guardrail,
  not a hard barrier.
- Negative: the CLI updates itself in the background, so the version can change
  between sessions.
- **Handoff folder:** `C:\Projects\deutsch-schreiben` is demoted to a fallback
  for files created in claude.ai chats. Never `cp -r` it over the repo, and
  never put licensed content in it. This replaces the one-time handoff
  assumption in ADR 0001.
- Follow-up work:
  - Test whether Bash can read a denied path; evaluate a sandbox or a hook.
  - Record the Claude Code version in `docs/environment.md`.
  - Check whether the private repo needs a guard of its own.
  - Revisit the rules when the answer-generation skill (Phase 2+) needs
    curated text from `private/`.

## Evidence / links

- Installed: Claude Code 2.1.332 (native installer, `stable` channel), VS Code
  extension installed in WSL.
- Rules and `CLAUDE.md` section committed in `544966b`.
- Test 1: the Read tool was refused for a dummy file in `private/sources/`;
  the agent did not try another way in.
- Test 2: committing a staged `x.pdf` was blocked by the guard
  (`.pdf` outside `examples/`, `docs/images/`).
- Setup steps: [docs/setup.md](../setup.md), section 8.
- Issue: #11
