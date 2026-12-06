#!/usr/bin/env python3
"""Export the backend collection from an Obsidian vault for GitHub."""

import argparse
import os
from pathlib import Path
import re
from urllib.parse import quote

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("vault", type=Path, help="Path to the Obsidian vault")
args = parser.parse_args()
source = args.vault.resolve() / "Notes/Backend from First Principles"
destination = Path(__file__).resolve().parents[1] / "backend-from-first-principles"
files = sorted(source.rglob("*.md"))
if not files:
    parser.error(f"No notes found in {source}")

def output_path(path):
    relative = path.relative_to(source)
    if relative.as_posix() == "Backend from First Principles.md":
        relative = Path("README.md")
    return destination / relative

mapping = {path.resolve(): output_path(path) for path in files}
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
