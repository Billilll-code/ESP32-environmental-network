# Contributing

Working rules for this project. They apply to people and AI assistants alike.

## Where things go

| Content | Location |
|---|---|
| Code, firmware, schematics | This repository |
| Technical notes needed while coding (pinouts, architecture, message format) | `docs/` |
| Raw research notes | `research/` |
| Decisions and open questions | `docs/decisions.md`, `docs/open-questions.md` |
| Readable, shareable documents (project brief, research summaries) | Google Drive: `projects/ESP32-environmental-network` |

The repository is the source of truth for technical detail. Drive documents
summarise it for readers and link back here.

## Branches

Name each branch after what it is used for, for example `bug-fix_dashboard` or
`add_database`. The full rule is in [docs/protocol.md](docs/protocol.md#branch-naming).

## Commits

- Keep each commit to one logical change.
- Write the title in the imperative, under about 60 characters
  (for example, `Add BME280 reading to sensor node`).
- Add a body when the reason for the change is not obvious.
- Never commit secrets. Copy `secrets.h.example` to `secrets.h`; `secrets.h` is gitignored.
- Do not add AI attribution lines to commit messages.
- Do not name people or AI assistants in repository files. The only exceptions are
  the copyright holder in `LICENSE`, the contributor in a `CHANGELOG.md` entry,
  and the author of a research note.

## Changelog

Every commit adds an entry to the top of [CHANGELOG.md](CHANGELOG.md), in the
format described there. Commit the changelog entry together with the change.

## Research

- One Markdown file per topic in `research/`, named in kebab-case
  (for example, `research/transport-options.md`).
- Use the template in [research/README.md](research/README.md).
- Always list sources.
- When a topic is settled, summarise it in the Drive research document and
  record the outcome in `docs/decisions.md`.

## Decisions

1. Open questions are listed in [docs/open-questions.md](docs/open-questions.md).
2. When one is decided, move it to [docs/decisions.md](docs/decisions.md) with the
   date, the decision and the reason.
3. Update the decisions table in the Drive project brief to match.

Architecture and circuit design decisions are made by the project owner.

## Firmware

- Arduino IDE with the Espressif ESP32 core.
- Each sketch lives in its own folder, and the folder name must match the `.ino` name.
- See [firmware/README.md](firmware/README.md) for setup.
