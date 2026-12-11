# Hardware notes

Research notes to support the circuit design. These are datasheet-level
constraints, not design decisions — verify against the specific modules bought.

The pin assignment that follows from these constraints is in
[architecture.md](architecture.md#nodes).

## ESP32-WROOM-32 DevKit

The boards in use are the **30-pin DOIT ESP32 DevKit V1** layout (ESP32-WROOM-32
module). Pin labels, top to bottom with the USB port at the bottom:

| Left side | Right side |
|---|---|
| EN | D23 |
| VP (GPIO36) | D22 (I2C SCL) |
| VN (GPIO39) | TX0 |
| D34 (LDR) | RX0 |
| D35 | D21 (I2C SDA) |
| D32 | D19 |
| D33 | D18 |
| D25 | D5 |
| D26 | D17 (TX2) |
| D27 (PIR) | D16 (RX2) |
| D14 | D4 |
| D12 | D2 (onboard LED) |
| D13 | D15 |
| GND | GND |
| VIN (5 V from USB, PIR supply) | 3V3 (BMP280, LDR divider) |

The right-hand column was confirmed from a board on 2026-12-11; the left-hand
column follows the standard DOIT V1 layout and is worth checking against the
silkscreen. Every pin the firmware uses (21, 22, 27, 34) and VIN exist on this
board, so the sketch needs no changes. In the Arduino IDE, either
**ESP32 Dev Module** or **DOIT ESP32 DEVKIT V1** works as the board type.

- GPIO is **3.3 V only** and not 5 V tolerant.
- Use **ADC1 pins (GPIO32–39)** for analog sensors. ADC2 cannot be read while Wi-Fi is on.
- GPIO34–39 are input-only and have no internal pull-ups.
- Avoid strapping pins (GPIO0, 2, 5, 12, 15) and GPIO6–11 (flash).
- Default I²C: SDA = GPIO21, SCL = GPIO22.
- ADC is noticeably non-linear near 0 V and 3.3 V; use 11 dB attenuation and calibration (`esp_adc_cal` / `analogReadMilliVolts`).

## BMP280 / BME280 (I²C)
- The sensors in hand are **BMP280** (temperature and pressure, no humidity),
  confirmed 2026-12-11. A BME280 (adds humidity) is a drop-in replacement: same
  pins, addresses and size. The firmware detects either by chip ID (BMP280 0x58,
  BME280 0x60) and sends `rh_pct` as `null` for a BMP280.
- Supply 3.3 V (many breakouts have a regulator and accept 3.3–5 V; check yours).
- I²C address 0x76 or 0x77 depending on SDO.
- The two are often mislabelled; the firmware prints which one it found at boot.
- On 6-pin boards (VCC, GND, SCL, SDA, CSB, SDO), tie **CSB to 3V3** for I²C and
  **SDO to GND** for address 0x76. The chip reads CSB at power-up: if it is low
  or floating it starts in SPI mode and never answers on I²C, and a reset is not
  enough to change that, only a power cycle.

## DHT22 (alternative)
- Single-wire digital; needs ~10 kΩ pull-up on data (often on the breakout).
- Minimum 2 s between reads.

## HC-SR501 PIR
- Supply 4.5–20 V (use the DevKit's 5 V / VIN pin).
- Output is ~3.3 V high, so it can connect directly to an ESP32 GPIO.
- ~30–60 s warm-up after power-on. Onboard pots set sensitivity and hold time; jumper sets single/repeat trigger.

## LDR + 10 kΩ divider
- Voltage divider between 3.3 V and GND, midpoint to an ADC1 pin.
- Choice of which leg is the LDR sets whether voltage rises or falls with light.

## MQ-2 (alternative)
- Heater needs 5 V at roughly 150 mA and a 24–48 h burn-in for stable readings.
- Analog output can reach ~5 V: needs a divider before an ESP32 ADC pin.
