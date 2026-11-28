# Environment baseline

Reference machine, recorded manually on **2026-11-28**.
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
| System Python | 3.11.15 *(not used for the project; uv manages its own)* |
| uv | 0.13.10 |
| Docker | 29.9.3 |
| Docker Compose | v5.7.1 |

## Checks

| Check | Result |
|---|---|
| `nvidia-smi` in WSL | ✅ GPU visible |
| `docker run --rm --gpus all nvidia/cuda:12.8.0-base-ubuntu24.04 nvidia-smi` | ✅ GPU visible in container |
| Image digest | `sha256:e778509d37d66475120929671500377524f7278478ba08131b07ef3ffcc0dce0` |
