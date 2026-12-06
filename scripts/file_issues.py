#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""File docs/issues/N*.md drafts as GitHub issues on badr375/NovaBoard.

Needs an authenticated `gh` CLI and GitHub Issues enabled on the repository.
Creates missing labels first. Idempotent: skips drafts whose title already
exists as an issue. Prints a mapping "N01 -> #12" to paste into the docs.

Usage: python3 -I scripts/file_issues.py [--dry-run]
"""
import json
import re
import subprocess
import sys
from pathlib import Path

REPO = "badr375/NovaBoard"  # never the upstream HeliBorg repository
ROOT = Path(__file__).resolve().parent.parent
LABEL_COLORS = {
    "agent:": "5319e7", "area:": "1d76db", "P0": "b60205", "P1": "d93f0b",
    "P2": "fbca04", "decision-needed": "0e8a16",
}


def gh(*args, input_text=None):
    out = subprocess.run(["gh", "api", *args], input=input_text, capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(f"gh api {' '.join(args)} failed: {out.stderr.strip()}")
    return json.loads(out.stdout) if out.stdout.strip() else None


def parse(path: Path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        raise ValueError(f"{path}: missing front matter")
    meta, body = m.groups()
    title = re.search(r'^title:\s*"(.*)"\s*$', meta, re.M).group(1)
    labels = [s.strip() for s in re.search(r"^labels:\s*\[(.*)\]\s*$", meta, re.M).group(1).split(",")]
    body = body.strip() + f"\n\n---\n_Draft `{path.stem.split('-')[0]}` from `docs/issues/{path.name}`._\n"
    return title, labels, body


def color_for(label):
    return next((c for prefix, c in LABEL_COLORS.items() if label.startswith(prefix)), "ededed")


def main():
    dry = "--dry-run" in sys.argv
    drafts = sorted((ROOT / "docs" / "issues").glob("N[0-9][0-9]-*.md"))
    parsed = [(p, *parse(p)) for p in drafts]
    if dry:
        for p, title, labels, _ in parsed:
            print(f"{p.stem[:3]}: {title}  {labels}")
        return 0

    repo_info = gh(f"repos/{REPO}")
    if not repo_info.get("has_issues"):
        print("GitHub Issues is disabled on this repository. Enable it in Settings > General > Features.")
        return 1

    existing_labels = {l["name"] for l in gh(f"repos/{REPO}/labels?per_page=100")}
    for label in sorted({l for _, _, labels, _ in parsed for l in labels} - existing_labels):
        gh(f"repos/{REPO}/labels", "-f", f"name={label}", "-f", f"color={color_for(label)}")
        print(f"created label {label}")

    existing = {i["title"]: i["number"] for i in gh(f"repos/{REPO}/issues?state=all&per_page=100")}
    for p, title, labels, body in parsed:
        key = p.stem[:3]
        if title in existing:
            print(f"{key} -> #{existing[title]} (already exists)")
            continue
        payload = json.dumps({"title": title, "body": body, "labels": labels})
        issue = gh(f"repos/{REPO}/issues", "--input", "-", input_text=payload)
        print(f"{key} -> #{issue['number']} {issue['html_url']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
