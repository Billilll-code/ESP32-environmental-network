# Firmware

Built with the **Arduino IDE** (2.x) and the Espressif ESP32 core.

Each sketch lives in its own folder, and the folder name must match the `.ino` name.

| Sketch | Runs on |
|---|---|
| `sensor_node/` | The 3 sensor nodes |

## Setup
1. Arduino IDE → Settings → *Additional boards manager URLs*:
   `https://espressif.github.io/arduino-esp32/package_esp32_index.json`
2. Boards Manager → install **esp32 by Espressif Systems**.
3. Select board **ESP32 Dev Module** and the right serial port.
4. In each sketch folder, copy `secrets.h.example` to `secrets.h` and fill it in.
5. Install the sensor libraries with Library Manager (list to be added once sensors are confirmed).

Your USB-serial driver may be needed (CP210x or CH340, depending on the DevKit).
