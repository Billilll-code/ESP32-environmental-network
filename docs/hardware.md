# Hardware notes

Research notes to support the circuit design. These are datasheet-level
constraints, not design decisions — verify against the specific modules bought.

The proposed pin assignment that follows from these constraints is in
[architecture.md](architecture.md#nodes).

## ESP32-WROOM-32 DevKit
- GPIO is **3.3 V only** and not 5 V tolerant.
- Use **ADC1 pins (GPIO32–39)** for analog sensors. ADC2 cannot be read while Wi-Fi is on.
- GPIO34–39 are input-only and have no internal pull-ups.
- Avoid strapping pins (GPIO0, 2, 5, 12, 15) and GPIO6–11 (flash).
- Default I²C: SDA = GPIO21, SCL = GPIO22.
- ADC is noticeably non-linear near 0 V and 3.3 V; use 11 dB attenuation and calibration (`esp_adc_cal` / `analogReadMilliVolts`).

## BME280 (I²C)
- Supply 3.3 V (many breakouts have a regulator and accept 3.3–5 V; check yours).
- I²C address 0x76 or 0x77 depending on SDO.
- Confirm it is a BME280 (chip ID 0x60), not a BMP280 (0x58, no humidity) — common mislabel.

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
