# Architecture

_Sections marked TBD depend on [open-questions.md](open-questions.md)._

## System overview

```
[Node 1] ─┐                        Laptop
[Node 2] ─┼── Wi-Fi ── MQTT ──> [ Mosquitto broker :1883 ]
[Node 3] ─┘   (PubSubClient)          │  envnet/#
                                       ▼
                             [ ingest.py (paho-mqtt) ] ──> [ SQLite ]
                                                                │
                                        [ Browser ] <── [ Streamlit dashboard ]
```

All devices join the same Wi-Fi network. Each node publishes its readings to
the Mosquitto broker on the laptop. The Python side subscribes to the broker,
so the nodes never talk to the dashboard directly.

## Nodes
- Three ESP32-WROOM-32 DevKit nodes, each representing one room.
- Every node carries the full sensor set: a BMP280 (temperature, pressure;
  the firmware also accepts a BME280, which adds humidity), HC-SR501 PIR motion,
  and an LDR divider; see [open-questions.md](open-questions.md) for the sensor choices
  still open.
- Telemetry every 10 s, plus an immediate message when motion starts or stops.
- Power: USB. Battery and deep sleep are TBD.
- Pin assignment (tested on one node 2026-12-11; to be confirmed as a decision):

  | Signal | ESP32 pin | Why |
  |---|---|---|
  | BMP280 SDA | GPIO21 | Default I²C pins |
  | BMP280 SCL | GPIO22 | Default I²C pins |
  | PIR OUT | GPIO27 | Plain GPIO, not a strapping or flash pin |
  | LDR divider midpoint | GPIO34 | ADC1, so it works while Wi-Fi is on; input-only is fine |

  Supply: BMP280 and LDR divider from 3.3 V, PIR from 5 V (VIN). See
  [hardware.md](hardware.md) for the constraints behind these choices.

## Transport
Wi-Fi + MQTT, with the laptop as the broker (decided 2026-11-29, see
[decisions.md](decisions.md)).

- Broker: Mosquitto on the laptop, port 1883, LAN only.
- Nodes: `PubSubClient` library, broker address in `secrets.h`.
- Python side: `paho-mqtt`.
- Each node sets a last-will message so the broker marks it `offline` if it
  drops off the network.

Topics and payloads: [protocol.md](protocol.md).

## Coordinator
Runs on the laptop. It has two parts:
- **Mosquitto**, which receives messages from the nodes and passes them on.
  Setup: [coordinator/README.md](../coordinator/README.md).
- **`ingest.py`**, a separate program that subscribes to `envnet/#`, stamps
  each message with the laptop's time and writes it to SQLite. It keeps
  recording while the dashboard is closed. `start.bat` starts both.

The laptop needs a fixed LAN IP address so that the nodes can find the broker.

## Data format
JSON over MQTT, one message per reading set. Specified in [protocol.md](protocol.md).

## Storage
SQLite ([research/database-options.md](../research/database-options.md)).
`coordinator/ingest.py` subscribes to `envnet/#` and writes one row per message
into a single `.db` file on the laptop, kept outside the repository and any
cloud-synced folder. Tables are in `coordinator/schema.sql`: one per MQTT topic
(`telemetry`, `motion_events`, `status_events`) plus `nodes` for room names.
Times are the laptop's arrival time in Unix milliseconds, UTC.

## Dashboard
Streamlit ([research/dashboard-frameworks.md](../research/dashboard-frameworks.md)).
Reads only from SQLite and never subscribes to MQTT itself; Live, History and
Health pages. Node IDs (`node1` to `node3`) are mapped to room names in the
`nodes` table, not in the firmware.
