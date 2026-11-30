# Open questions

Decisions still to make. Anything in the repository that depends on these is a
placeholder. When one is settled, move it to [decisions.md](decisions.md).

| # | Topic | Options | Status |
|---|---|---|---|
| 1 | Data storage | Live only, CSV log, SQLite, or a time-series database | Researched in [database-options.md](../research/database-options.md); SQLite recommended and currently preferred; not yet decided |
| 2 | Dashboard framework | Streamlit, Dash, NiceGUI, Flask/FastAPI + web page, or Grafana | Researched in [dashboard-frameworks.md](../research/dashboard-frameworks.md); Streamlit recommended; not yet decided |
| 3 | Temperature / humidity sensor | BME280 or DHT22 | Open; BME280 preferred, and the sensor node sketch assumes it |
| 4 | Light vs gas sensor | LDR or MQ-2 | Open; the sensor node sketch assumes LDR |
| 5 | Power | USB only, or battery + deep sleep later | Open |
| 6 | Schematic tool | KiCad, Fritzing, or hand-drawn scans | Open |
| 7 | MQTT topic layout and node pins | As proposed in [protocol.md](protocol.md) and [architecture.md](architecture.md) | Proposed 2026-11-29; to be confirmed |
