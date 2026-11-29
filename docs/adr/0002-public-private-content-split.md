# 0002. Public code, private licensed content

- **Status:** Accepted
- **Date:** 2026-11-28 *(accepted 2026-11-29, after both repositories were created on GitHub)*
- **Deciders:** Anas Abdulhkim

## Context

The answer-generation skill relies on material from a commercial exam-preparation
book: writing technique, phrase lists (*Redemittel*), model answers, and scans of
tasks. This material is copyrighted and must not be published. At the same time the
code, documentation and evaluation harness should be public on GitHub as a portfolio
project, including CI.

## Decision drivers

- Never publish licensed content, including by accident (git history is permanent)
- Public repo must still be understandable and runnable with sample data
- CI must work without access to private content
- Simple to maintain for one person

## Options considered

### A — Everything in one private repo
- Pros: simplest.
- Cons: nothing to show publicly; defeats the portfolio goal.

### B — Git submodule pointing to a private repo
- Pros: versions pinned together.
- Cons: the public repo references a URL others cannot clone; submodules add
  friction; CI checkout fails without extra credentials.

### C — Separate private repo, checked out into a git-ignored folder *(chosen)*
- Public repo ignores `private/`. The private repo is cloned to that path.
- Code finds content via a setting (default `./private`, overridable by an
  environment variable, e.g. `DS_PRIVATE_DIR`).
- Public repo ships `examples/` with self-written sample tasks so the pipeline and
  CI run without private content.
- Pros: clean separation, both parts versioned, CI uses examples only.
- Cons: two repos to commit to; the link between versions is not enforced.

### D — Local folder outside any repo
- Pros: zero setup.
- Cons: no versioning or backup of the curated content.

## Decision

Option C: public code repository plus a separate private content
repository cloned into the git-ignored `private/` directory.

## Consequences

- Positive: safe by default; portfolio shows the full pipeline; CI independent of
  licensed data.
- Negative: two repositories; sample tasks must be written by hand.
- Guard rails: `.gitignore` excludes `private/`, inbox and source scans; consider a
  pre-commit check that blocks files from those paths.
- Scope of the private repo: it holds only DVC pointer files, the source inventory
  and curated or derived text such as ground-truth transcriptions. Raw scans, photos and
  PDFs are never committed to git; they exist only in the DVC cache and on the DVC remote
  (USB drive) — see [ADR 0003](0003-data-versioning-with-dvc.md).
- Done: private repo created and pushed (`deutsch-schreiben-private`, GitHub, private).
- Follow-up: write 2–3 sample tasks in `examples/` so the pipeline and CI run without
  private content (tracked as a GitHub issue).
