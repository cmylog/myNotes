# myNotes

My study notes, organized by topic.

## Collections

- [Backend from First Principles](backend-from-first-principles/README.md) — backend fundamentals, HTTP, databases, security, scaling, and deployment.

## Updating from Obsidian

The Obsidian vault is the editing source. To refresh the published backend notes:

```sh
python3 scripts/export_backend.py "/path/to/obsidian_notes"
git diff
git add backend-from-first-principles
git commit -m "Update backend notes"
git push
```

The exporter converts Obsidian links into relative Markdown links. References to notes outside this collection appear as plain text until those collections are published. If a source note is renamed or deleted, remove its old published file before committing.

Future collections will have their own top-level folders.
