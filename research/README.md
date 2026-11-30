# Research

Working notes from research, kept here before the relevant parts are
summarised in the Google Drive research document. These notes are also a
reference while coding, so keep them organised and consistently formatted.

## Rules
- One file per topic, named in kebab-case (for example, `transport-options.md`).
- Use the template below.
- Always list sources.
- When a topic leads to a decision, record it in [docs/decisions.md](../docs/decisions.md).

## Template

```markdown
# <Topic>

**Question:** What are we trying to find out?
**Date:** YYYY-MM-DD
**Author:** <name>

## Summary
Two or three sentences with the answer.

## Findings
- Key points, with numbers where possible.

## Options compared
| Option | Pros | Cons |
|---|---|---|

## Recommendation
What we should do, and why.

## Sources
- [Title](URL)
```

## Index
| Topic | File | Status |
|---|---|---|
| Transport options (ESP-NOW, Wi-Fi + MQTT, HTTP) | [transport-options.md](transport-options.md) | Done; MQTT chosen 2026-11-29 |
| Database options (CSV, SQLite, InfluxDB, TimescaleDB, MongoDB) | [database-options.md](database-options.md) | Done; SQLite recommended, not yet decided |
| Dashboard frameworks (Streamlit, Dash, NiceGUI, Flask/FastAPI, Grafana) | [dashboard-frameworks.md](dashboard-frameworks.md) | Done; Streamlit recommended, not yet decided |
