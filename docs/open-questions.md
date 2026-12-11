# Open questions

Decisions still to make. Anything in the repository that depends on these is a
placeholder. When one is settled, move it to [decisions.md](decisions.md).

| # | Topic | Options | Status |
|---|---|---|---|
| 1 | Data storage | Live only, CSV log, SQLite, or a time-series database | SQLite recommended in [database-options.md](../research/database-options.md) and working on hardware since 2026-12-11; to be confirmed as a decision |
| 3 | Humidity sensor | Go without, replace the BMP280s with BME280s, or add a separate humidity sensor (DHT22, AHT20, SHT31) | Open; the sensors in hand are BMP280 (no humidity). The firmware handles BMP280 and BME280 |
| 4 | Light vs gas sensor | LDR or MQ-2 | Open; the sensor node sketch assumes LDR |
| 5 | Power | USB only, or battery + deep sleep later | Open |
| 6 | Schematic tool | KiCad, Fritzing, or hand-drawn scans | Open |
| 7 | MQTT topic layout and node pins | As in [protocol.md](protocol.md) and [architecture.md](architecture.md) | Working on one node since 2026-12-11; to be confirmed as a decision |
| 8 | Node housing | 3D-printed case, off-the-shelf project box, or laser-cut enclosure | Open. Needs airflow for the BMP280 (and away from the ESP32's heat), a window for the LDR, the PIR dome facing out, and USB access |
