# Data versioning with DVC — how it is set up and used

Decision and reasons: [ADR 0003](adr/0003-data-versioning-with-dvc.md).
Test records: [verification/2026-11-29-dvc-setup.md](verification/2026-11-29-dvc-setup.md).

## Concepts in one minute

| Term | Meaning here |
|---|---|
| **Workspace** | The files you see, e.g. `private/sources/telc-dtz-pt-2024/*.pdf` |
| **Pointer file** (`*.dvc`) | Small text file tracked by git; records checksum, file count and size of a tracked folder |
| **Cache** (`private/.dvc/cache/`) | Local store of every version of every tracked file, addressed by checksum |
| **Remote** (`usb`) | Second store on the USB drive; target of `dvc push`, source of `dvc pull` |

Git versions the *pointers*, DVC versions the *data*. Checking out an old git commit and
running `dvc checkout` restores the data exactly as it was at that commit.

## Where things live

```
~/projects/deutsch-schreiben/              public repo (GitHub, later)
└── private/                               private repo — ignored by the public repo
    ├── .dvc/
    │   ├── config                         remote definition (git)
    │   └── cache/                         local data store (not in git)
    ├── .dvcignore
    ├── sources.yaml                       source inventory (git)
    ├── ground-truth/…/*.yaml              ground truth (git)
    └── sources/
        ├── .gitignore                     written by DVC: hides the data folders from git
        ├── telc-dtz-pt-2024/              data (DVC)
        ├── telc-dtz-pt-2024.dvc           pointer (git)
        ├── telc-dtz-uebungstest/          data (DVC)
        ├── telc-dtz-uebungstest.dvc       pointer (git)
        ├── course-material/               data (DVC)
        └── course-material.dvc            pointer (git)

D:\dvc-storage\deutsch-schreiben-private\  remote on USB drive
(= /mnt/d/dvc-storage/deutsch-schreiben-private in WSL)
```

**Rule of thumb:** small text that is read and reviewed → git. Binary files → DVC.
**Granularity:** one DVC entry per source folder. DVC still tracks files individually
inside, so adding one photo stores and pushes only that photo.

## Setup as executed (2026-11-28/29)

```bash
# Private repo
cd ~/projects/deutsch-schreiben/private
git init

# DVC as an isolated global CLI (like pre-commit)
uv tool install dvc
dvc config --global core.analytics false     # no usage statistics

# Remote on the USB drive
ls /mnt/d/dvc-storage                         # drive visible in WSL?
mkdir -p /mnt/d/dvc-storage/deutsch-schreiben-private
dvc init
dvc remote add -d usb /mnt/d/dvc-storage/deutsch-schreiben-private   # -d = default

# Track the sources, one entry per source folder
dvc add sources/telc-dtz-pt-2024 sources/telc-dtz-uebungstest sources/course-material

# Commit pointers + metadata, push data
git add .
git commit -m "Track sources with DVC; add source inventory and ground truth"
dvc push
dvc status -c                                 # → cache and remote in sync
```

Resulting `.dvc/config`:

```ini
[core]
    remote = usb
['remote "usb"']
    url = /mnt/d/dvc-storage/deutsch-schreiben-private
```

Before `dvc add`, all source files were checked against the checksums in
`sources.yaml` (`sha256sum -c`). See the verification record for an issue found there.

## Everyday workflows

### Add a new source file (e.g. a new teacher photo)

```bash
cd ~/projects/deutsch-schreiben/private
cp <photo> sources/course-material/teacher-YYYY-MM-DD-NN.jpg
dvc add sources/course-material             # updates the pointer file
# add an entry to sources.yaml (checksum computed from the stored file)
git add sources/course-material.dvc sources.yaml
git commit -m "Add teacher photo YYYY-MM-DD-NN"
dvc push
```

### Replace a file (e.g. a better re-scan)

Same as above. The old version stays in the cache and on the remote and can be
restored from the previous commit.

### Check the state

```bash
dvc status        # workspace vs. pointer files (missing/changed files?)
dvc status -c     # local cache vs. remote (anything not pushed?)
```

### Restore

```bash
dvc checkout      # workspace ← local cache
dvc pull          # workspace ← remote (fetch + checkout), e.g. on a new machine
```

### Go back to an older version of the data

```bash
git checkout <commit> -- sources/telc-dtz-pt-2024.dvc
dvc checkout sources/telc-dtz-pt-2024.dvc
```

## The USB drive

- Needed only for `dvc push`, `dvc pull` and `dvc status -c`; daily work uses the local cache.
- WSL mounts drives present at WSL start. If `/mnt/d` is missing or empty after
  plugging in the drive:
  ```bash
  sudo mkdir -p /mnt/d && sudo mount -t drvfs D: /mnt/d
  ```
- If Windows assigns a different letter (e.g. `E:`):
  ```bash
  dvc remote modify usb url /mnt/e/dvc-storage/deutsch-schreiben-private
  ```
- Never edit, rename or delete anything inside `D:\dvc-storage\` by hand.

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `dvc push` fails: path not found | USB drive not mounted in WSL → mount command above |
| `dvc status` reports changed folder | A file was added, removed or edited → `dvc add <folder>` (intended) or `dvc checkout` (undo) |
| `git status` in `private/` shows PDFs/images | Folder not tracked by DVC yet → `dvc add <folder>` |
| Public repo shows `private/` | `.gitignore` broken — stop, do not commit (pre-commit guard also blocks it) |

## Not yet done

- Private repo on GitHub as git remote for the pointer files (Phase 1, GitHub step).
- `dvc.yaml` pipelines for extraction caching (Phase 2).
- Script that generates checksums in `sources.yaml` from stored files (Phase 2).
