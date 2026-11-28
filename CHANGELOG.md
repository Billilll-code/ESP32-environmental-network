# Changelog

This file tracks every change to the repository. It helps find where a bug
was introduced or where the code may have broken. It may be written by AI,
but every entry is reviewed by a person before it is committed.

Add a new entry at the **top** for each commit, using this format:

```markdown
## YYYY-MM-DD, contributor, commit title

### Overview
What was done in this commit.
- Files changed

### Bugs
Bugs reported, and whether and how they were fixed.

### Next steps
Suggested next steps.
```

---

## 2026-11-28, Julian, Organise repository and add working rules

### Overview
Tidied the repository layout and added project working rules.
- `CHANGELOG.md`: moved from `docs/Changes.md` and given its first entries
- `CONTRIBUTING.md`: new; working rules for commits, changelog, research and decisions
- `docs/decisions.md`: new; decisions made so far
- `docs/open-questions.md`: decided items moved to `docs/decisions.md`
- `docs/architecture.md`: filled in what is decided
- `README.md`: hardware quantities for three full nodes, laptop coordinator, new layout
- `research/README.md`: research note rules and template
- `coordinator/README.md`, `dashboard/README.md`: updated for the laptop / Python decision
- `data/README.md`, `tests/README.md`: new, so the folders are tracked
- `src/`: removed (duplicated `firmware/`, `coordinator/` and `dashboard/`)

### Bugs
None.

### Next steps
- Research transport options (ESP-NOW, Wi-Fi + MQTT, HTTP) in `research/`
- Research data storage options
- Confirm sensor choices and buy enough for three nodes

## 2026-11-28, Julian, Add initial project scaffold

### Overview
Created the initial project structure.
- `README.md`, `LICENSE` (MIT), `.gitignore`
- `firmware/sensor_node/`: placeholder sketch and `secrets.h.example`
- `docs/`: hardware notes, architecture outline, open questions
- `coordinator/`, `dashboard/`, `hardware/schematics/`: placeholders

### Bugs
None.

### Next steps
Settle the open questions in `docs/open-questions.md`.
