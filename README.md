# ESP32 Environmental Sensor Network

A small wireless sensor network: three ESP32 sensor nodes read environmental
sensors and send their readings to a coordinator, which feeds a live dashboard.

> Status: early setup. Architecture and circuit design are in progress — see
> [docs/architecture.md](docs/architecture.md) and [docs/open-questions.md](docs/open-questions.md).

## Hardware

| Item | Qty | Notes |
|---|---|---|
| ESP32 dev board (ESP32-WROOM-32 DevKit) | 4 | 3 sensor nodes + 1 coordinator (or coordinator on a laptop, then 3) |
| BME280 (or DHT22) | 1 | Temperature / humidity; BME280 also gives pressure |
| HC-SR501 PIR motion sensor | 1 | |
| LDR + 10 kΩ resistor (or MQ-2 gas sensor) | 1 | LDR is simpler to start |
| Breadboards + jumper wires | 4 sets | |
| USB cables + 5 V power | 4 | |

Wiring notes and pin constraints: [docs/hardware.md](docs/hardware.md).

## Repository layout

```
firmware/sensor_node/  Sensor node sketch (Arduino IDE)
coordinator/           Coordinator: ESP32 firmware or laptop-side gateway
dashboard/             Dashboard that displays the readings
hardware/schematics/   Circuit schematics, breadboard layouts, datasheets
docs/                  Architecture, hardware notes, decisions
```

## Getting started

Firmware is built with the Arduino IDE and the Espressif ESP32 core. Setup steps: [firmware/README.md](firmware/README.md).

## License

MIT — see [LICENSE](LICENSE).
