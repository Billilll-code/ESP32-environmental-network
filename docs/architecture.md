# Architecture

_Owned by Julian. Sections marked TBD depend on [open-questions.md](open-questions.md)._

## System overview

```
[Node 1] ─┐
[Node 2] ─┼──(transport: TBD)──> [Laptop: coordinator] ──> [storage: TBD] ──> [Python dashboard]
[Node 3] ─┘
```

## Nodes
- Three ESP32-WROOM-32 DevKit nodes, each representing one room.
- Every node carries the full sensor set: temperature / humidity (BME280 or DHT22),
  PIR motion (HC-SR501), and light (LDR) or gas (MQ-2).
- Sample rates and power: TBD.

## Transport
TBD: ESP-NOW, Wi-Fi + MQTT, or HTTP.

## Coordinator
Runs on the laptop (Python). Receives readings from all nodes and passes them
to storage and the dashboard.

## Data format
TBD: message schema, units, node IDs, timestamps. Will be specified in
`docs/protocol.md` once the transport is chosen.

## Dashboard
Python; framework TBD. Shows live readings per node (room).
