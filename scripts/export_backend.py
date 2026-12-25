#!/usr/bin/env python3
"""Export a study-note collection from an Obsidian vault for GitHub."""

import argparse
import os
from pathlib import Path
import re
from urllib.parse import quote

collections = {
    "backend-from-first-principles": "Backend from First Principles",
    "real-developer-life-in-it": "Real Developer Life in IT",
    "productivity-and-time-management": "Productivity and Time Management",
    "ai-agents": "AI Agents",
    "system-design": "System Design",
    "software-performance": "Software Performance",
}
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("vault", type=Path, help="Path to the Obsidian vault")
parser.add_argument("--collection", choices=collections, default="backend-from-first-principles")
args = parser.parse_args()
title = collections[args.collection]
source = args.vault.resolve() / "Notes" / title
root = Path(__file__).resolve().parents[1]
destination = root / args.collection
files = sorted(source.rglob("*.md"))
if not files:
    parser.error(f"No notes found in {source}")

def output_path(path):
    relative = path.relative_to(source)
    if relative.as_posix() == title + ".md":
        relative = Path("README.md")
    return destination / relative

mapping = {path.resolve(): output_path(path) for path in files}
for slug, other_title in collections.items():
    if slug == args.collection:
        continue
    other_source = args.vault.resolve() / "Notes" / other_title
    for path in other_source.rglob("*.md"):
        relative = path.relative_to(other_source)
        if relative.as_posix() == other_title + ".md":
            relative = Path("README.md")
        published = root / slug / relative
        if published.is_file():
            mapping[path.resolve()] = published
external = set()
for path in files:
    output = output_path(path)

    def convert(match):
        target, _, label = match.group(1).partition("|")
        note, separator, heading = target.partition("#")
        label = label or heading or Path(note).name
        if not note:
            resolved = path.resolve()
        else:
            note = note if note.endswith(".md") else note + ".md"
            candidates = [
                args.vault.resolve() / note,
                path.parent / note,
                source / note,
            ]
            resolved = next((p.resolve() for p in candidates if p.resolve() in mapping), None)
        if resolved not in mapping:
            external.add(target)
            return label
        url = "" if not note else quote(os.path.relpath(mapping[resolved], output.parent), safe="/")
        if separator:
            anchor = re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-")
            url += "#" + quote(anchor)
        return f"[{label}]({url})"

    text = re.sub(r"\[\[([^\]\n]+)\]\]", convert, path.read_text())
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(text)

print(f"Exported {len(files)} notes to {destination}")
if external:
    print(f"Rendered {len(external)} references to unpublished notes as plain text.")
