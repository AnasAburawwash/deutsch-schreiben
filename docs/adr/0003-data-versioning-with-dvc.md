# 0003. Data versioning and caching with DVC

- **Status:** Accepted
- **Date:** 2026-11-28
- **Deciders:** Anas Abdulhkim

## Context

The pipeline processes binary inputs (scans, photos, PDFs) through expensive steps
(preprocessing, OCR, possibly GPU models). Requirements:

- A file that was already processed must **not** be processed again.
- Inputs and intermediate results must be versioned (re-scans replace old scans).
- Licensed data must stay off GitHub (ADR 0002) and should stay off cloud storage.
- Results of the OCR benchmark must be reproducible.

Git is not suited for large binaries, and caching by hand is error-prone.

## Decision drivers

- Skip unchanged work automatically (content-based, not name-based)
- Versioning of binary data with history
- Local storage only
- Established tool (learning value for MLOps)

## Options considered

### A — Own manifest script
Key = SHA-256 of input + tool + tool version + settings; skip if result exists.
- Pros: simple, ~50 lines, no dependency.
- Cons: no data versioning; caching and pipeline logic must be maintained by hand.

### B — DVC *(chosen)*
- Pros: content-addressed storage, versioning via small `.dvc` pointer files in git,
  pipelines (`dvc.yaml`) re-run only stages whose inputs, code or parameters changed,
  `dvc.lock` records exact checksums; established MLOps tool.
- Cons: extra tool to learn; one more layer when debugging.

### C — Git LFS
- Pros: transparent for git users.
- Cons: versioning only, no pipeline caching; GitHub LFS storage is cloud-based.

## Decision

Use DVC for data versioning and pipeline caching, with a **local remote on a USB drive**.

## How it works

- The readable folder structure lives in the private content repo
  (`sources/`, `extracted/`, …). Git tracks only `.dvc` pointer files and `dvc.lock`.
- The data itself is stored in the remote, addressed by checksum:

  ```
  D:\dvc-storage\                       # USB drive, created 2026-11-28
  └── deutsch-schreiben-private\        # one subfolder per project
      └── files\md5\ab\cdef…            # managed by DVC — never edit by hand
  ```

  From WSL: `/mnt/d/dvc-storage/deutsch-schreiben-private`.
- Pipeline stages declare tool version and settings in `params.yaml`; changing them
  re-runs only the affected stage. `--force` re-runs deliberately.

## Consequences

- Positive: no duplicate work; identical files stored once; full history of scans
  and results; the USB drive is also an **off-disk backup**.
- Negative: the USB drive must be connected for `dvc push` / `dvc pull`
  (local work with the DVC cache does not need it).
- WSL mounts drives that are present when WSL starts. If the USB drive is plugged
  in later and `/mnt/d` is missing or empty: `sudo mkdir -p /mnt/d && sudo mount -t drvfs D: /mnt/d`.
- If Windows assigns a different drive letter, update the remote path
  (`dvc remote modify`). Changing the remote location later is one command.
- Follow-up: decide where `dvc.yaml` lives (public vs. private repo) in Phase 2;
  consider a second backup location later.
