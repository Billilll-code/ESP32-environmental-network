# Decisions

Settled project decisions. Add new ones at the bottom and keep the Drive
project brief in step. Reasons marked _To add_ are still to be filled in. Open items are in [open-questions.md](open-questions.md).

| # | Date | Topic | Decision | Reason |
|---|---|---|---|---|
| 1 | 2026-11-28 | Toolchain | Arduino IDE with the Espressif ESP32 core | This works seemlessly with the ESP32, some problems emerged with platformIO |
| 2 | 2026-11-28 | Coordinator | The laptop, not a 4th ESP32 | Keeping the entire post-node archetecture on the laptop improves simplicity |
| 3 | 2026-11-28 | Sensor placement | Every node carries all sensor types | Each node models a different room |
| 4 | 2026-11-28 | Dashboard stack | Python | This reduces the additional skills that must be learned for this project, and eliminates the need to install third party software |
| 5 | 2026-11-29 | Transport | Wi-Fi + MQTT, with the laptop running Mosquitto as the broker. Nodes publish with PubSubClient; the Python side subscribes with paho-mqtt | Needs no extra hardware because the laptop is already the coordinator, suits a steady stream of small readings, and reports when a node drops off. See [transport-options.md](../research/transport-options.md). Topics and payloads in [protocol.md](protocol.md) |
| 6 | 2026-12-11 | Dashboard framework | Streamlit, reading only from SQLite; a separate ingest service writes the database | Pure Python and the least code for the Live, History and Health pages; refreshing every 2 s is enough for readings every 10 s. See [dashboard-frameworks.md](../research/dashboard-frameworks.md) |
