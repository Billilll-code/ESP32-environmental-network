# Architecture

_Sections marked TBD depend on [open-questions.md](open-questions.md)._

## System overview

```
[Node 1] ─┐                        Laptop
[Node 2] ─┼── Wi-Fi ── MQTT ──> [ Mosquitto broker :1883 ]
[Node 3] ─┘   (PubSubClient)          │  envnet/#
                                       ▼
                             [ Python coordinator / dashboard ] ──> [storage: SQLite, proposed]
                                   (paho-mqtt)
```

All devices join the same Wi-Fi network. Each node publishes its readings to
the Mosquitto broker on the laptop. The Python side subscribes to the broker,
so the nodes never talk to the dashboard directly.

## Nodes
- Three ESP32-WROOM-32 DevKit nodes, each representing one room.
- Every node carries the full sensor set. The firmware sketch currently assumes
  BME280 (temperature, humidity, pressure), HC-SR501 PIR motion, and an LDR
  divider; see [open-questions.md](open-questions.md) for the sensor choices
  still open.
- Telemetry every 10 s, plus an immediate message when motion starts or stops.
- Power: USB. Battery and deep sleep are TBD.
- Proposed pin assignment (to be confirmed in the circuit design):

  | Signal | ESP32 pin | Why |
  |---|---|---|
  | BME280 SDA | GPIO21 | Default I²C pins |
  | BME280 SCL | GPIO22 | Default I²C pins |
  | PIR OUT | GPIO27 | Plain GPIO, not a strapping or flash pin |
  | LDR divider midpoint | GPIO34 | ADC1, so it works while Wi-Fi is on; input-only is fine |

  Supply: BME280 and LDR divider from 3.3 V, PIR from 5 V (VIN). See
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
- **Python code** that subscribes to `envnet/#`, timestamps each message, and
  passes it to storage and the dashboard. This can be part of the dashboard
  process rather than a separate program.

The laptop needs a fixed LAN IP address so that the nodes can find the broker.

## Data format
JSON over MQTT, one message per reading set. Specified in [protocol.md](protocol.md).

## Storage
TBD. SQLite is recommended in
[research/database-options.md](../research/database-options.md) and is the
leading option, but it is not decided yet (see [open-questions.md](open-questions.md)).
If it is chosen, the coordinator's Python code writes each message to a single
`.db` file on the laptop, kept outside the repository and any cloud-synced folder.

## Dashboard
Python; framework TBD (Streamlit, Dash, or FastAPI + web page). Subscribes to
the broker with `paho-mqtt` and shows live readings per node (room). Node IDs
(`node1` to `node3`) are mapped to room names in the dashboard, not in the firmware.
