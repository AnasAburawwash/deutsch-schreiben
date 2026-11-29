#!/usr/bin/env python3
"""Create labels, milestones, issues and the Projects board from backlog.yaml.

Safe to re-run: existing labels are updated, existing milestones and issues
(matched by exact title) are skipped.

Usage (from the repo root):
    uv run --with pyyaml scripts/github/bootstrap.py --dry-run   # print the plan only
    uv run --with pyyaml scripts/github/bootstrap.py             # do it

Requires the GitHub CLI (`gh`), authenticated, with the `project` scope:
    gh auth refresh -s project
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).parent
DEFAULT_REPO = "AnasAburawwash/deutsch-schreiben"
DEFAULT_BOARD = "deutsch-schreiben"


def gh(*args: str) -> str:
    """Run a gh command and return stdout; stop with a clear message on failure."""
    result = subprocess.run(["gh", *args], capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(f"gh {' '.join(args)}\n{result.stderr.strip()}")
    return result.stdout.strip()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--repo", default=DEFAULT_REPO, help="owner/name (default: %(default)s)")
    ap.add_argument("--backlog", type=Path, default=HERE / "backlog.yaml")
    ap.add_argument("--board", default=DEFAULT_BOARD, help="Projects board title (default: %(default)s)")
    ap.add_argument("--skip-project", action="store_true", help="do not create or fill the board")
    ap.add_argument("--dry-run", action="store_true", help="print the plan, change nothing")
    args = ap.parse_args()

    data = yaml.safe_load(args.backlog.read_text(encoding="utf-8"))
    repo, dry = args.repo, args.dry_run

    # 1. Labels (--force makes this idempotent: create or update).
    for lab in data["labels"]:
        print(f"label      {lab['name']}")
        if not dry:
            gh("label", "create", lab["name"], "--repo", repo, "--color", lab["color"],
               "--description", lab["description"], "--force")

    # 2. Milestones (the REST API is the only way; gh has no milestone command).
    existing_ms: set[str] = set()
    if not dry:
        out = gh("api", "-X", "GET", f"repos/{repo}/milestones", "--paginate", "-f", "state=all",
                 "--jq", ".[].title")
        existing_ms = set(out.splitlines())
    for ms in data["milestones"]:
        if ms["title"] in existing_ms:
            print(f"milestone  {ms['title']}  (exists, skipped)")
            continue
        print(f"milestone  {ms['title']}")
        if not dry:
            gh("api", f"repos/{repo}/milestones", "-f", f"title={ms['title']}",
               "-f", f"description={ms['description']}")

    # 3. Issues, matched by exact title.
    urls: list[str] = []
    existing: dict[str, str] = {}
    if not dry:
        listed = json.loads(gh("issue", "list", "--repo", repo, "--state", "all",
                               "--limit", "1000", "--json", "title,url"))
        existing = {i["title"]: i["url"] for i in listed}
    for issue in data["issues"]:
        title = issue["title"]
        state = "closed" if issue.get("closed") else "open"
        if title in existing:
            print(f"issue      {title}  (exists, skipped)")
            urls.append(existing[title])
            continue
        print(f"issue      [{state}] {issue['milestone']} :: {title}")
        if dry:
            continue
        cmd = ["issue", "create", "--repo", repo, "--title", title,
               "--body", (issue.get("body") or "").strip() or "_No further description yet._",
               "--milestone", issue["milestone"]]
        for lab in issue.get("labels", []):
            cmd += ["--label", lab]
        url = gh(*cmd).splitlines()[-1]
        if issue.get("closed"):
            gh("issue", "close", url, "--reason", "completed")
        urls.append(url)

    # 4. Board (Projects v2, owned by the user and linked to the repo).
    if args.skip_project:
        return
    print(f"board      {args.board}  ({len(data['issues'])} issues)")
    if dry:
        return
    owner = repo.split("/")[0]
    projects = json.loads(gh("project", "list", "--owner", owner, "--format", "json"))["projects"]
    found = next((p for p in projects if p["title"] == args.board), None)
    if found is None:
        found = json.loads(gh("project", "create", "--owner", owner, "--title", args.board,
                              "--format", "json"))
        gh("project", "link", str(found["number"]), "--owner", owner, "--repo", repo)
    number = str(found["number"])
    for url in urls:
        gh("project", "item-add", number, "--owner", owner, "--url", url)
    print(f"done: {found.get('url', 'board ' + number)}")


if __name__ == "__main__":
    main()
