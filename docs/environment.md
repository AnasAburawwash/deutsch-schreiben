# Environment baseline

Reference machine, recorded manually on **2026-11-28**; Python environment and OCR tools added **2026-11-30**.
Planned: regenerate this file with `scripts/env_report.py`.

## Windows host

| Item | Value |
|---|---|
| Windows | 10.0.26300.9974 |
| WSL | 2.6.3.0 |
| WSL kernel | 6.6.87.2-1 |
| WSLg | 1.0.71 |
| Distros | Ubuntu (default, WSL2), docker-desktop (WSL2) |

## GPU

| Item | Value |
|---|---|
| GPU | NVIDIA GeForce RTX 5060 Ti (Blackwell) |
| VRAM | 8151 MiB GDDR7 (≈ 2.8–3.1 GiB used by the Windows desktop at idle) |
| Driver (Windows) | 610.88 (DCH) |
| Driver user-space in WSL | 610.57.01 |
| Max CUDA version supported by driver | 13.3 |

## Ubuntu (WSL2)

| Item | Value |
|---|---|
| Distribution | Ubuntu 24.04.4 LTS (noble) |
| Kernel | 6.6.87.2-microsoft-standard-WSL2 |
| CPU threads | 16 |
| RAM available to WSL | 15 GiB (+ 4 GiB swap) |
| Disk (`/`) | 1007 GB, 949 GB free |

## Tools

| Tool | Version |
|---|---|
| git | 2.43.0 |
| System Python | `/usr/bin/python3` 3.12.3 (Ubuntu); a pyenv shim with 3.11.15 comes first on PATH *(neither is used by the project)* |
| Project Python | 3.12.16, uv-managed (`.python-version`, `python-preference = "only-managed"`) |
| uv | 0.13.10 |
| Docker | 29.9.3 |
| Docker Compose | v5.7.1 |
| DVC | 3.67.1 (`uv tool install dvc`) |
| Tesseract | *pending: installed via apt by the owner* |

## Checks

| Check | Result |
|---|---|
| `nvidia-smi` in WSL | ✅ GPU visible |
| `docker run --rm --gpus all nvidia/cuda:12.8.0-base-ubuntu24.04 nvidia-smi` | ✅ GPU visible in container |
| Image digest | `sha256:e778509d37d66475120929671500377524f7278478ba08131b07ef3ffcc0dce0` |

## Python environment (`uv.lock`)

Exact versions of all packages are in `uv.lock`; the GPU-relevant ones:

| Package | Version | Source |
|---|---|---|
| torch | 2.14.1+cu130 | PyTorch index `cu130` |
| torchvision | 0.29.1+cu130 | PyTorch index `cu130` |
| CUDA runtime (in torch) | 13.0 | `nvidia-*` wheels from PyPI |
| cuDNN | 9.24.0 | `nvidia-cudnn-cu13` from PyPI |

## GPU check with PyTorch (2026-11-30)

Command: see [setup.md](setup.md), section 7.

| Check | Result |
|---|---|
| `torch.cuda.is_available()` | ✅ `True` |
| Device / compute capability | NVIDIA GeForce RTX 5060 Ti / (12, 0) |
| `torch.cuda.get_arch_list()` | `sm_75, sm_80, sm_86, sm_90, sm_100, sm_120` ✅ contains `sm_120` |
| 4096×4096 matmul on GPU | ✅ runs, result finite |
| Peak memory of the check | 272 MiB |
| Free / total VRAM at the time (desktop running) | 6691 / 8151 MiB |
