#!/usr/bin/env python3
"""Pre-commit guard: block licensed or private content from the public repo.

Called by pre-commit with the list of staged files as arguments.
Exits with 1 (commit blocked) if any file breaks a rule, 0 otherwise.

Rules (see ADR 0002):
  1. No files inside private-content folders (private*, ground-truth, sources,
     inbox, extracted, curated) — at any depth, any spelling of "private".
  2. No source-inventory files (sources.yaml / sources.yml).
  3. No scans, photos, PDFs or Word files outside the allow-listed folders.

Only standard library — no dependencies.
"""

from __future__ import annotations

import sys
from pathlib import PurePosixPath

# Folder names that hold private content (compared case-insensitively).
BLOCKED_DIRS = {"ground-truth", "sources", "inbox", "extracted", "curated"}

# Any folder whose name contains this word is treated as private
# (catches private/, _private-draft/, private-content/, ...).
BLOCKED_DIR_WORD = "private"

BLOCKED_FILENAMES = {"sources.yaml", "sources.yml"}

# Binary document/image types that typically carry licensed content.
BLOCKED_EXTENSIONS = {
    ".pdf", ".jpg", ".jpeg", ".png", ".heic", ".heif",
    ".tif", ".tiff", ".webp", ".bmp", ".gif", ".docx", ".doc",
}

# Folders where such files ARE allowed (self-made examples, doc diagrams).
ALLOWED_PREFIXES = ("examples/", "docs/images/")


def check(path_str: str) -> str | None:
    """Return a reason string if the file must not be committed, else None."""
    path = PurePosixPath(path_str.replace("\\", "/"))
    dirs = [part.lower() for part in path.parts[:-1]]

    for d in dirs:
        if BLOCKED_DIR_WORD in d:
            return f"inside a private folder ('{d}/')"
        if d in BLOCKED_DIRS:
            return f"inside a private-content folder ('{d}/')"

    if path.name.lower() in BLOCKED_FILENAMES:
        return "source inventory file (belongs to the private repo)"

    if path.suffix.lower() in BLOCKED_EXTENSIONS:
        if not str(path).startswith(ALLOWED_PREFIXES):
            allowed = ", ".join(ALLOWED_PREFIXES)
            return f"'{path.suffix}' file outside allowed folders ({allowed})"

    return None


def main(argv: list[str]) -> int:
    problems = [(f, reason) for f in argv if (reason := check(f))]
    if not problems:
        return 0

    print("Commit blocked: possible licensed/private content (ADR 0002).\n")
    for f, reason in problems:
        print(f"  ✗ {f}\n      → {reason}")
    print(
        "\nRemove these files from the commit with:  git restore --staged <file>\n"
        "If a file is really self-made and public, move it to examples/ or docs/images/."
    )
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
