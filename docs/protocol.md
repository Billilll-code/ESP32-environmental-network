# MQTT protocol

_Confirmed as decision 8 in [decisions.md](decisions.md) (2026-12-11). To change
a payload, follow [Changing the format](#changing-the-format)._

## Broker

- **Mosquitto** running on the laptop, plain MQTT on TCP port **1883**.
- Nodes find the broker by the laptop's LAN IP address, set as `MQTT_HOST` in
  each node's `secrets.h`. The laptop needs a fixed address (see
  [coordinator/README.md](../coordinator/README.md)).
- Nodes publish with QoS 0 (PubSubClient can only publish at QoS 0). Losing an
  occasional reading is acceptable because a new one arrives a few seconds later.

## Topics

All topics share the root `envnet/`, followed by the node ID.

| Topic | Published by | When | Retained | Payload |
|---|---|---|---|---|
| `envnet/<node_id>/status` | Node (and broker, as last will) | On connect, and by the broker if the node drops off | Yes | `online` or `offline` |
| `envnet/<node_id>/telemetry` | Node | Every 10 s | No | JSON, see below |
| `envnet/<node_id>/motion` | Node | Each time the PIR output changes | No | JSON, see below |

Node IDs are short, lowercase, and fixed per board: `node1`, `node2`, `node3`.
Map IDs to room names in the database's `nodes` table (`coordinator/set_room.py`),
not in the firmware, so moving a node to
another room needs no reflashing.

Useful subscriptions:

| Subscribe to | Gets |
|---|---|
| `envnet/#` | Everything (dashboard, debugging) |
| `envnet/+/telemetry` | Readings from all nodes |
| `envnet/+/status` | Which nodes are online (retained, so a new subscriber learns this at once) |
| `envnet/node2/#` | Everything from one node |

### Why one JSON message per reading set

One telemetry message holds all of a node's readings from the same moment.
The dashboard parses one message and gets a consistent row, which maps directly
to a CSV or SQLite row later. The alternative is one topic per quantity
(`envnet/node1/temperature`, ...). That is easier to inspect by eye, but splits a
sample across several messages that can arrive separately.

## Payloads

### `telemetry`

```json
{
  "node": "node1",
  "seq": 42,
  "uptime_ms": 421337,
  "temp_c": 22.41,
  "rh_pct": 48.2,
  "pressure_hpa": 1013.6,
  "light_mv": 1874,
  "motion": true,
  "rssi_dbm": -61
}
```

| Field | Type | Unit | Notes |
|---|---|---|---|
| `node` | string | | Same as the node ID in the topic |
| `seq` | integer | | Counts up from 0 at boot. A gap means lost messages; a drop to 0 means a reboot |
| `uptime_ms` | integer | ms | `millis()` on the node |
| `temp_c` | number or `null` | °C | BMP280 or BME280. `null` if the sensor did not answer |
| `rh_pct` | number or `null` | % RH | BME280 only; always `null` with a BMP280 |
| `pressure_hpa` | number or `null` | hPa | BMP280 or BME280 |
| `light_mv` | integer | mV | LDR divider voltage at the ADC pin (calibrated by `analogReadMilliVolts`). Whether it rises or falls with light depends on the divider wiring |
| `motion` | boolean | | `true` if the PIR output was high at any time since the previous telemetry message |
| `rssi_dbm` | integer | dBm | Wi-Fi signal strength at the node |

### `motion`

```json
{ "node": "node1", "seq": 43, "uptime_ms": 425120, "motion": true }
```

Sent as soon as the PIR output changes, so the dashboard can show motion without
waiting for the next telemetry message. Note that the HC-SR501 holds its output
high for the time set by its onboard potentiometer, so `false` arrives only after
that hold time.

`seq` is shared between `telemetry` and `motion` messages from the same node.

## Timestamps

The nodes have no real-time clock. The coordinator stamps each message with the
laptop's time when it arrives, which is accurate to well under a second on a
LAN. `seq` and `uptime_ms` let the coordinator detect lost messages and reboots.
If node-side timestamps are needed later, the nodes can get the time over NTP
with `configTime()`, which needs internet access on the Wi-Fi network.

## Changing the format

If a payload changes in a way that breaks the dashboard, add a `"v": 2` field
and keep the old fields until the dashboard handles both.

---

# Branch naming

Name each branch after what it is used for: a short verb for the kind of work,
an underscore, then the part of the project it touches.

| Branch | Used for |
|---|---|
| `bug-fix_dashboard` | Fixing a bug in the dashboard |
| `add_database` | Adding a database for storing readings |
| `add_branch-naming-rule` | Adding this rule |

- Use lowercase letters, digits and hyphens. Join words within each part with a
  hyphen, and separate the two parts with one underscore.
- Keep one purpose per branch. Unrelated work goes on its own branch.
