# ESP32 Environmental Sensor Network

A small wireless sensor network. Three ESP32 sensor nodes each read a set of
environmental sensors and send their readings to a laptop, which stores them
and shows them on a live dashboard. Each node represents a different room.

> **Status:** early setup. Transport is decided (Wi-Fi + MQTT, Mosquitto on the
> laptop). A first sensor node sketch and the broker config exist but have not
> been tested on hardware yet. Circuit design, storage (SQLite is the leading
> option) and the dashboard framework are still open. See [docs/architecture.md](docs/architecture.md), [docs/decisions.md](docs/decisions.md)
> and [docs/open-questions.md](docs/open-questions.md).

## System at a glance

```
[Node 1] ─┐
[Node 2] ─┼── Wi-Fi / MQTT ──> [Laptop: Mosquitto broker] ──> [Python coordinator + dashboard]
[Node 3] ─┘                                                              │
                                                                         ▼
                                                           [storage: SQLite proposed]
```

## Hardware

Every node carries the full sensor set, so sensors are needed in threes.

| Item | Qty | Notes |
|---|---|---|
| ESP32 dev board (ESP32-WROOM-32 DevKit) | 3 (+1 spare) | One per node; the laptop is the coordinator |
| BME280 (or DHT22) | 3 | Temperature / humidity; BME280 also gives pressure |
| HC-SR501 PIR motion sensor | 3 | |
| LDR + 10 kΩ resistor (or MQ-2 gas sensor) | 3 | LDR is simpler to start |
| Breadboard + jumper wires | 3 sets | |
| USB cable + 5 V supply | 3 | |
| Laptop | 1 | Runs the coordinator and dashboard |

Wiring notes and pin constraints: [docs/hardware.md](docs/hardware.md).

## Repository layout

```
firmware/sensor_node/   Sensor node sketch (Arduino IDE)
coordinator/            Laptop side: Mosquitto config and Python receiver
dashboard/              Dashboard that displays the readings (Python)
hardware/schematics/    Circuit schematics, breadboard layouts, datasheets
docs/                   Architecture, hardware notes, decisions, open questions
research/               Research notes, one file per topic
data/                   Local sensor logs (not committed)
tests/                  Tests for the Python code
```

Readable, shareable documents (project brief, research summaries) live in the
project's Google Drive folder. See [CONTRIBUTING.md](CONTRIBUTING.md) for what
goes where.

## Getting started

Firmware is built with the Arduino IDE and the Espressif ESP32 core. Setup
steps: [firmware/README.md](firmware/README.md).

## Contributing

Working rules (commits, changelog, research notes, decisions):
[CONTRIBUTING.md](CONTRIBUTING.md). Change history: [CHANGELOG.md](CHANGELOG.md).

## License

MIT. See [LICENSE](LICENSE).
