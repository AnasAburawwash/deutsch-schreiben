# 0001. Development environment

- **Status:** Accepted
- **Date:** 2026-11-28
- **Deciders:** Anas Abdulhkim

## Context

The reference machine runs Windows with an NVIDIA RTX 5060 Ti (8 GB). Planned
components include GPU-based document tools (layout-aware PDF extraction, possibly a
local vision-language model), a German grammar checker served from a container,
Python scripts, and Claude Code as the agent. Most ML/OCR tooling is developed and
tested on Linux. The environment must be reproducible and documented, because the
project is also a portfolio piece.

## Decision drivers

- GPU access for PyTorch-based tools
- Compatibility with Linux-first ML tooling
- Fast file I/O for virtual environments, installs and git
- Reproducibility (pinned versions, documented steps)
- Familiar editor (VS Code)

## Options considered

### OS layer
- **Native Windows** — no extra layer; but frequent path/dependency issues with ML
  tools, and the Docker engine runs in WSL2 anyway.
- **WSL2 Ubuntu** *(chosen)* — Linux userland, GPU passthrough from the Windows
  driver, same base as Docker Desktop.

### Repository location
- **`C:\Projects\...` accessed as `/mnt/c/...`** — reachable by Windows tools; but
  cross-filesystem I/O from WSL is slow and permission semantics differ.
- **Linux filesystem `~/projects/deutsch-schreiben`** *(chosen)* — fast, recommended
  by Microsoft; Windows tools reach it via `\\wsl.localhost\Ubuntu\...` or VS Code WSL.

### Python environment manager
- **pip + venv** — standard, but no lockfile and no Python version management.
- **conda** — good for binary deps, but heavy and slower; lock files less common.
- **uv** *(chosen)* — fast, `pyproject.toml` + `uv.lock`, manages Python versions per project.

### uv installation
- **snap (`astral-uv`)** — sandboxed confinement and automatic updates can cause path
  issues and unplanned version changes.
- **Official standalone installer** *(chosen)* — single binary in `~/.local/bin`,
  updates controlled with `uv self update`.

### Containers
- **Docker Engine installed inside Ubuntu** — independent of Docker Desktop, but a
  second engine and separate GPU setup.
- **Docker Desktop with WSL integration** *(chosen)* — already installed; provides
  `docker` in Ubuntu and GPU support for containers.

### Editor
- **VS Code with the WSL extension** *(chosen)* — UI on Windows, tools (terminal,
  Python, git, Claude Code) run inside Ubuntu. Opened with `code .` from WSL.

## Decision

WSL2 Ubuntu 24.04 with the repo in the Linux filesystem, Python managed by uv
(official installer), containers via Docker Desktop's WSL integration, VS Code via
the WSL extension.

## Consequences

- Positive: Linux-native tooling, verified GPU access in WSL and in Docker,
  reproducible Python environments via `uv.lock`.
- Negative: the Claude desktop app cannot attach folders inside WSL; files prepared in
  chat are handed over via a Windows folder and copied in (one-time, Phase 1).
  *Update 2026-11-29: Claude Code now runs inside WSL and edits the repo directly;
  the handoff folder is only a fallback — see [ADR 0005](0005-claude-code-in-wsl-permissions.md).*
- **No NVIDIA driver or CUDA toolkit inside WSL** — the Windows driver is shared.
  PyTorch wheels ship their own CUDA runtime.
- RTX 50 series (Blackwell) requires a PyTorch build for **CUDA ≥ 12.8**; older
  builds fail with "no kernel image is available".
- About 3 GB of the 8 GB VRAM is used by the Windows desktop; tools must fit in ~5 GB.
- Follow-up: choose and pin the project Python version when `pyproject.toml` is
  created; add `scripts/env_report.py` to regenerate `docs/environment.md`.

## Evidence / links

- Baseline checks: [docs/environment.md](../environment.md)
- Steps: [docs/setup.md](../setup.md)
