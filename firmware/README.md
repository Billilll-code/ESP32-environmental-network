# Firmware

Built with the **Arduino IDE** (2.x) and the Espressif ESP32 core.

Each sketch lives in its own folder, and the folder name must match the `.ino` name.

| Sketch | Runs on |
|---|---|
| `sensor_node/` | The 3 sensor nodes |

`sensor_node` reads a BMP280 or BME280 (detected automatically), an HC-SR501 PIR and an LDR divider and publishes
over MQTT. Tested on a 30-pin DOIT ESP32 DevKit V1 with a BMP280 on 2026-12-11.
Pins and wiring: [docs/hardware.md](../docs/hardware.md) and the README's wiring table.

## Setup
1. Arduino IDE → Settings → *Additional boards manager URLs*:
   `https://espressif.github.io/arduino-esp32/package_esp32_index.json`
2. Boards Manager → install **esp32 by Espressif Systems**.
3. Select board **DOIT ESP32 DEVKIT V1** (or **ESP32 Dev Module**) and the right serial port.
4. In each sketch folder, copy `secrets.h.example` to `secrets.h` and fill it in.
   For the sensor node, set a different `NODE_ID` (`node1`, `node2`, `node3`) on each
   board and set `MQTT_HOST` to the laptop's IP address.
5. Install these libraries with Library Manager:
   - **PubSubClient** by Nick O'Leary (MQTT)
   - **Adafruit BMP280 Library** and **Adafruit BME280 Library** (accept the prompt to install Adafruit Unified Sensor and Adafruit BusIO)

## Checking a node
Open the Serial Monitor at 115200 baud and press EN. A working node prints which
sensor it found (`BMP280 found` or `BME280 found`), then `MQTT connected`,
then one telemetry line every 10 s. On the laptop, `coordinator/mqtt_listen.py`
shows the same messages arriving at the broker. Topics and payloads:
[docs/protocol.md](../docs/protocol.md).

Your USB-serial driver may be needed (CP210x or CH340, depending on the DevKit).
