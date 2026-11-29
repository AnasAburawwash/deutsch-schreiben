# Setup

How to reproduce the development environment. Verified on the reference machine
(see [environment.md](environment.md)). Reasons for each choice: [ADR 0001](adr/0001-development-environment.md).

## Prerequisites (Windows)

- Windows 10/11 with WSL2 and an Ubuntu 24.04 distro
- Recent NVIDIA driver installed **on Windows** (supports CUDA ≥ 12.8)
- Docker Desktop (WSL2 backend)
- VS Code with the **WSL** extension

Check in PowerShell:

```powershell
wsl --version
wsl -l -v          # Ubuntu must show VERSION 2
nvidia-smi
```

## 1. GPU in WSL

Do **not** install an NVIDIA driver or the CUDA toolkit inside Ubuntu. The Windows
driver is shared with WSL. Check inside Ubuntu:

```bash
nvidia-smi
```

## 2. Docker in WSL

Docker Desktop → Settings → Resources → WSL integration → enable **Ubuntu** →
Apply & restart. Reopen the Ubuntu terminal, then:

```bash
docker --version
docker compose version
docker run --rm --gpus all nvidia/cuda:12.8.0-base-ubuntu24.04 nvidia-smi
```

The last command must print the GPU table from inside a container.

## 3. uv

Use the official installer (not the snap package):

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Open a new terminal and check:

```bash
which uv        # → ~/.local/bin/uv
uv --version
```

## 4. git identity

```bash
git config --global user.name "Your Name"
git config --global user.email "<id>+<user>@users.noreply.github.com"   # or a verified GitHub email
git config --global init.defaultBranch main
git config --global --list
```

The email must be verified on GitHub for commits to link to the profile.
The noreply address keeps the real email out of public history.

## 5. Repository

Keep the repo in the Linux filesystem, not under `/mnt/c`:

```bash
mkdir -p ~/projects && cd ~/projects
git clone <repo-url> deutsch-schreiben     # or create it as in Phase 1
cd deutsch-schreiben
code .                                     # bottom-left must show "WSL: Ubuntu"
```

## 6. Pre-commit checks

Blocks licensed/private content and other mistakes before every commit
(see ADR 0002 and `.pre-commit-config.yaml`).

```bash
uv tool install pre-commit      # CLI in its own isolated environment
pre-commit install              # registers the hook in .git/hooks/
pre-commit autoupdate           # pins the newest hook versions
pre-commit run --all-files      # first full run
```

`uv tool install` installs a command-line tool globally for your user, isolated
from any project environment (like `pipx`).

## 7. Python environment

*Added once `pyproject.toml` exists (Phase 2).*

## 8. Claude Code

Decisions and limits: [ADR 0005](adr/0005-claude-code-in-wsl-permissions.md).
Install **inside Ubuntu**, not in PowerShell.

```bash
echo "${ANTHROPIC_API_KEY:-unset}"                 # must print "unset" (see Troubleshooting)
curl -fsSL https://claude.ai/install.sh | bash -s stable
claude --version
claude doctor
```

The native installer puts the binary in `~/.local/bin` and updates itself in the
background; `stable` is the release channel. Log in with your Claude account on the
first start of `claude`.

VS Code (opened with `code .` from the repo, bottom-left shows "WSL: Ubuntu"): install the
**Claude Code** extension in the WSL context ("Install in WSL: Ubuntu"). The extension
brings its own copy of the binary; it is separate from the `claude` in the terminal.

The permission rules live in `.claude/settings.json` (committed). Personal overrides go
into `.claude/settings.local.json` (git-ignored). Check the active rules with
`/permissions` inside Claude Code.

**Verify the rules** (after install or after changing the settings):

1. Create a dummy file `private/sources/_denytest.txt` in a normal terminal. In Claude Code,
   ask it to read that file — the Read tool must be refused. Delete the dummy file afterwards.
2. In a normal terminal, `touch x.pdf && git add x.pdf && git commit -m "test guard"` must be
   blocked by the guard. Clean up with `git restore --staged x.pdf && rm x.pdf`.

Claude Code only stages changes; the owner runs `git commit` and `git push`.

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `docker: command not found` in Ubuntu | WSL integration for Ubuntu not enabled in Docker Desktop |
| `source ~/.local/bin/env: No such file` after installing uv | Harmless; recent installers don't create it. `~/.local/bin` is already on PATH |
| PyTorch: "no kernel image is available" | PyTorch build too old for RTX 50 series; install a build for CUDA ≥ 12.8 |
| Slow installs / git in the repo | Repo is under `/mnt/c`; move it to `~/projects` |
| `claude: command not found` | `~/.local/bin` not on PATH: `echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc && source ~/.bashrc` |
| `claude` works in the terminal but not in the VS Code extension, or the reverse | They are two separate installs; check both |
| Billed per use although you have a subscription | `ANTHROPIC_API_KEY` is set and takes precedence; unset it |
