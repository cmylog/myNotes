# myNotes

My study notes, organized by topic.

## Collections

- [Backend from First Principles](backend-from-first-principles/README.md) — backend fundamentals, HTTP, databases, security, scaling, and deployment.
- [Real Developer Life in IT](real-developer-life-in-it/README.md) — developer workflows, teamwork, production, cloud, AI tools, and career growth.
- [Productivity and Time Management](productivity-and-time-management/README.md) — prioritization, focus, daily planning, habits, and routines.
- [AI Agents](ai-agents/README.md) — how agents use a computer: tool calls, accessibility trees, and cloud virtual machines.
- [System Design](system-design/README.md) — software architecture and system design: MVC, monoliths, three-tier architecture, and scaling.
- [Software Performance](software-performance/README.md) — where latency comes from (work, transmission, waiting), the trade-offs behind performance tricks, and how to reason about slow software.

## Updating from Obsidian

The Obsidian vault is the editing source. To refresh the published backend notes:

```sh
python3 scripts/export_backend.py "/path/to/obsidian_notes"
git diff
git add backend-from-first-principles
git commit -m "Update backend notes"
git push
```

To refresh the Real Developer Life in IT notes:

```sh
python3 scripts/export_backend.py "/path/to/obsidian_notes" --collection real-developer-life-in-it
git diff
git add real-developer-life-in-it
git commit -m "Update developer life notes"
git push
```

The exporter converts Obsidian links into relative Markdown links, including links to other published collections listed in the script. References to unpublished notes appear as plain text. If a source note is renamed or deleted, remove its old published file before committing.

To refresh the Productivity and Time Management notes:

```sh
python3 scripts/export_backend.py "/path/to/obsidian_notes" --collection productivity-and-time-management
git diff
git add productivity-and-time-management
git commit -m "Update productivity notes"
git push
```

To refresh the AI Agents notes:

```sh
python3 scripts/export_backend.py "/path/to/obsidian_notes" --collection ai-agents
git diff
git add ai-agents
git commit -m "Update AI agents notes"
git push
```

To refresh the System Design notes:

```sh
python3 scripts/export_backend.py "/path/to/obsidian_notes" --collection system-design
git diff
git add system-design
git commit -m "Update system design notes"
git push
```

To refresh the Software Performance notes:

```sh
python3 scripts/export_backend.py "/path/to/obsidian_notes" --collection software-performance
git diff
git add software-performance
git commit -m "Update software performance notes"
git push
```

Future collections will have their own top-level folders.
