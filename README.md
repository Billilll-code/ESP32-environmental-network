# ESP32 Environmental Sensor Network

A small wireless sensor network. Three ESP32 sensor nodes each read temperature,
pressure, motion and light, and send their readings over Wi-Fi to a laptop. The laptop runs an MQTT broker, stores the readings and shows them on a
live Python dashboard. Each node represents a different room.

> **Status:** working prototype. One sensor node on a breadboard sends
> temperature, pressure, light and motion to the laptop, which stores them in
> SQLite and shows them on a Streamlit dashboard (tested 2026-12-11). Next: build
> the other two nodes, draw the schematic and design a housing. See
> [Next Steps](#next-steps), [docs/decisions.md](docs/decisions.md) and
> [docs/open-questions.md](docs/open-questions.md).

## Features

- Three identical sensor nodes, one per room, each carrying the full sensor set
- Temperature and pressure (BMP280; a BME280 adds humidity), motion (HC-SR501 PIR) and light level (LDR divider)
- Readings every 10 seconds, plus an instant message whenever motion starts or stops
- The dashboard sees at once when a node goes offline (MQTT last-will message)
- No cloud services: everything runs on the local Wi-Fi network and the laptop

## Physical Circuit

<!-- ![One sensor node on a breadboard](images/physical-circuit.png) -->
_Image to be added: photo of one assembled sensor node._

## System Overview

```
[Node 1] ─┐
[Node 2] ─┼── Wi-Fi / MQTT ──> [Laptop: Mosquitto broker] ──> [ingest.py] ──> [SQLite]
[Node 3] ─┘                                                                     │
                                                    [Browser] <── [Streamlit dashboard]
```

<!-- ![System overview diagram](images/system-overview.png) -->
_Image to be added: system overview diagram._

## Hardware Components

Every node carries the full sensor set, so sensors are needed in threes.

| Component | Quantity | Purpose |
| --- | --- | --- |
| ESP32 dev board (30-pin DOIT ESP32 DevKit V1, ESP32-WROOM-32) | 3 (+1 spare) | Microcontroller and Wi-Fi, one per node |
| BMP280 breakout (or BME280) | 3 | Temperature and pressure; a BME280 also gives humidity |
| HC-SR501 PIR motion sensor | 3 | Motion detection |
| LDR + 10 kΩ resistor (or MQ-2 gas sensor) | 3 | Light level; LDR is simpler to start |
| Breadboard + jumper wires | 3 sets | Circuit assembly |
| USB cable + 5 V supply | 3 | Power and programming |
| Laptop | 1 | Runs the MQTT broker, coordinator and dashboard |

> The BMP280 and BME280 look the same and use the same pins. The firmware detects
> which one is fitted and prints it at boot. With a BMP280, humidity is sent as
> `null` and the dashboard shows "–".

## Wiring

Per node, for the 30-pin DOIT ESP32 DevKit V1. Tested on one node on
2026-12-11. The reasons behind each pin are in [docs/hardware.md](docs/hardware.md),
and the board's full pinout too.

| ESP32 Pin | Component | Component Pin | Function |
| --- | --- | --- | --- |
| 3V3 | BMP280 | VCC | Power |
| GND | BMP280 | GND | Ground |
| GPIO21 | BMP280 | SDA | I²C data |
| GPIO22 | BMP280 | SCL | I²C clock |
| 3V3 | BMP280 | CSB | Selects I²C (6-pin boards only) |
| GND | BMP280 | SDO | I²C address 0x76 (6-pin boards only) |
| VIN (5 V) | HC-SR501 | VCC | Power (needs 4.5–20 V) |
| GND | HC-SR501 | GND | Ground |
| GPIO27 | HC-SR501 | OUT | Motion output (3.3 V high) |
| 3V3 | LDR divider | Top leg | Divider supply |
| GPIO34 | LDR divider | Midpoint | Light level (analog) |
| GND | LDR divider | Bottom leg | Ground |

> ESP32 pins are 3.3 V only. Analog sensors must use an ADC1 pin (GPIO32–39),
> because ADC2 pins cannot be read while Wi-Fi is on. On a 6-pin BMP280 board,
> CSB must be high at power-up or the sensor starts in SPI mode and does not
> answer on I²C.

## Circuit Diagram

<!-- ![Circuit diagram of one sensor node](images/circuit-diagram.png) -->
_Image to be added: breadboard or circuit diagram of one sensor node._

### Schematic View

<!-- ![Schematic of one sensor node](images/schematic.png) -->
_Image to be added: schematic of one sensor node. The schematic tool is still open._

## Dashboard

<!-- ![Dashboard Live page](images/dashboard-live.png) -->
_Image to be added: screenshot of the dashboard's Live page with real readings._

The dashboard has three pages:
- **Live:** one card for each node heard from in the last 15 minutes, refreshed every 2 s
- **History:** temperature, pressure, light (and humidity with a BME280) over 1 hour to 7 days, motion events, and a CSV download
- **Health:** lost messages, reboots, online/offline changes and Wi-Fi signal

Details: [dashboard/README.md](dashboard/README.md).

## How It Works

1. Each node connects to the Wi-Fi network and then to the Mosquitto broker on
   the laptop, using the laptop's fixed IP address.
2. On connecting, the node publishes `online` to `envnet/<node>/status`. It also
   leaves a last-will message, so the broker publishes `offline` for it if the
   node drops off the network.
3. Every 10 seconds the node reads the BMP280 (or BME280) and the LDR divider and publishes
   one JSON message to `envnet/<node>/telemetry`:
   ```json
   {"node": "node1", "seq": 42, "uptime_ms": 421337, "temp_c": 22.41, "rh_pct": 48.2,
    "pressure_hpa": 1013.6, "light_mv": 1874, "motion": true, "rssi_dbm": -61}
   ```
4. Whenever the PIR output changes, the node publishes to `envnet/<node>/motion`
   straight away, without waiting for the next telemetry message.
5. The Python code on the laptop subscribes to `envnet/#`, stamps each message
   with the laptop's time (the nodes have no clock), and passes it to storage and
   the dashboard.

The light reading is the voltage at the divider midpoint. With the LDR as the
top leg and the 10 kΩ resistor as the bottom leg:

```
V_out = 3.3 V × 10 kΩ / (R_LDR + 10 kΩ)
```

The LDR's resistance falls in brighter light, so `V_out` rises with light in this
arrangement. Swapping the two legs reverses that.

> The HC-SR501 needs 30–60 seconds to settle after power-on, so expect some false
> motion at first. Its onboard potentiometers set the sensitivity and how long the
> output stays high.

Full topic list and payload fields: [docs/protocol.md](docs/protocol.md).
Architecture: [docs/architecture.md](docs/architecture.md).

## Software

### Dependencies

- [Arduino IDE](https://www.arduino.cc/en/software) (2.x) with the Espressif ESP32 core
- PubSubClient library by Nick O'Leary (MQTT)
- Adafruit BMP280 Library and Adafruit BME280 Library (install Adafruit Unified Sensor and Adafruit BusIO)
- [Mosquitto](https://mosquitto.org/download/) MQTT broker on the laptop
- Python 3.11 or newer with `paho-mqtt` (see [coordinator/requirements.txt](coordinator/requirements.txt))
  and Streamlit (see [dashboard/requirements.txt](dashboard/requirements.txt))

### Installation

1. **Broker:** install Mosquitto on the laptop, open port 1883 in the firewall and
   give the laptop a fixed IP address. Step by step: [coordinator/README.md](coordinator/README.md).
2. **Firmware:** add the ESP32 board URL to the Arduino IDE and install the
   libraries. Step by step: [firmware/README.md](firmware/README.md).
3. In `firmware/sensor_node/`, copy `secrets.h.example` to `secrets.h`. Fill in
   the Wi-Fi details, set `MQTT_HOST` to the laptop's IP address, and give each
   board its own `NODE_ID` (`node1`, `node2`, `node3`).
   > `secrets.h` is gitignored, so Wi-Fi passwords never end up in the repository.
4. Open [sensor_node.ino](firmware/sensor_node/sensor_node.ino), select
   **ESP32 Dev Module** and the board's port, and click Upload.
5. Repeat steps 3 and 4 for each node.

### Usage

**One click (Windows):** double-click `start.bat` in the repository folder. It
starts the Mosquitto broker, the ingest service and the dashboard, each in its
own window, installs the Python packages the first time, and opens the
dashboard in the browser. `start-demo.bat` does the same plus three simulated
nodes, for testing without hardware. `stop.bat` closes them all again. For a
desktop shortcut, right-click `start.bat` → *Show more options* → *Send to* →
*Desktop (create shortcut)*.

**By hand:** start the broker on the laptop, then, from the repository root, start the
ingest service (stores every reading) and the dashboard, each in its own
terminal:

```
pip install -r coordinator/requirements.txt -r dashboard/requirements.txt
python coordinator/ingest.py
streamlit run dashboard/app.py
```

The dashboard opens at <http://localhost:8501>. Power the nodes, or run
`python coordinator/fake_nodes.py` to simulate three nodes without hardware.
Name the rooms with `python coordinator/set_room.py node1 Kitchen`.

The database is stored outside the repository (`%LOCALAPPDATA%\envnet\envnet.db`
on Windows), because OneDrive can corrupt a SQLite file while it is being written.
`coordinator/mqtt_listen.py` still prints raw messages for debugging.

## Troubleshooting

| Problem | Possible Cause | Solution |
| --- | --- | --- |
| Node never connects to Wi-Fi | 5 GHz network or wrong password | The ESP32 only supports 2.4 GHz; check `WIFI_SSID` and `WIFI_PASSWORD` |
| Node prints `MQTT connect failed, state -2` | Broker unreachable | Check `MQTT_HOST`, that Mosquitto runs with `-c mosquitto.conf`, and the firewall rule |
| Node prints `state 5` | Broker requires a password | Set `MQTT_USER` / `MQTT_PASSWORD` in `secrets.h` |
| Listener works on the laptop but nodes cannot connect | Firewall or different networks | Allow port 1883 on a *Private* network; keep nodes and laptop off guest Wi-Fi |
| `No BME280 or BMP280 found` | Wiring, solder joints, or CSB low | Check SDA/SCL and the header joints; on a 6-pin board tie CSB to 3V3 and power-cycle. Run an I²C scan to confirm the sensor answers at 0x76 or 0x77 |
| Node prints `MQTT connect failed, state -2` and `netstat -an \| findstr 1883` shows only `127.0.0.1:1883` | Mosquitto Windows service running in localhost-only mode | Stop the "Mosquitto Broker" service and set it to Manual, then use `start.bat` |
| Dashboard shows old or simulated nodes | Nodes seen earlier are kept in the database | Only nodes heard from in the last 15 minutes get a card; delete one with `python coordinator/set_room.py --remove node2` |
| `temp_c` is `null` | Sensor not answering | As above |
| Humidity always shows "–" | The sensor is a BMP280 | Expected: the BMP280 has no humidity sensor |
| Motion triggers on its own after power-on | PIR warm-up | Wait 30–60 s after powering the node |
| Light reading stuck near 0 or 3300 mV | Divider wiring | Check the LDR and 10 kΩ resistor meet at GPIO34 |
| No serial port in the Arduino IDE | Missing USB driver | Install the CP210x or CH340 driver, depending on the board |

## Next Steps

- [ ] Build nodes 2 and 3 and give each its own `NODE_ID`
- [ ] Draw the schematic (tool still to choose, see open question 6)
- [ ] Design a housing for the nodes: ventilated so the BMP280 reads room air, a window for the LDR, the PIR dome facing out, and access to the USB port (open question 8)
- [ ] Decide on humidity: keep the BMP280, swap to BME280, or add a humidity sensor (open question 3)
- [ ] Start the ingest service automatically when the laptop starts

## Repository Layout

```
firmware/sensor_node/   Sensor node sketch (Arduino IDE)
start.bat               Starts broker, ingest and dashboard (start-demo.bat adds simulated nodes, stop.bat stops all)
coordinator/            Laptop side: Mosquitto config, ingest service, SQLite schema
dashboard/              Streamlit dashboard that displays the readings
hardware/schematics/    Circuit schematics, breadboard layouts, datasheets
docs/                   Architecture, protocol, hardware notes, decisions, open questions
research/               Research notes, one file per topic
data/                   Local sensor logs (not committed)
tests/                  Tests for the Python code
```

Readable, shareable documents (project brief, research summaries) live in the
project's Google Drive folder.

## Contributing

Working rules (branches, commits, changelog, research notes, decisions):
[CONTRIBUTING.md](CONTRIBUTING.md). Change history: [CHANGELOG.md](CHANGELOG.md).

## References

- [Espressif Arduino-ESP32 documentation](https://docs.espressif.com/projects/arduino-esp32/en/latest/)
- [Mosquitto documentation](https://mosquitto.org/documentation/)
- [Eclipse Paho MQTT Python client](https://eclipse.dev/paho/files/paho.mqtt.python/html/)
- Research notes in [research/](research/), with their own source lists

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).
