# Open questions

Decisions for Julian. Anything in the scaffold that depends on these is a placeholder.

1. ~~**Toolchain**~~ — decided 2026-11-28: **Arduino IDE** with the Espressif ESP32 core.
2. **Coordinator** — 4th ESP32 as a gateway, or the laptop?
3. **Transport** — ESP-NOW (no router needed), Wi-Fi + MQTT, or HTTP?
4. **Sensor placement** — one sensor type per node, or a mix?
5. **Temp/humidity sensor** — BME280 or DHT22?
6. **Light vs gas** — LDR or MQ-2?
7. **Dashboard stack** — e.g. Python (Streamlit / FastAPI + web page), Grafana + InfluxDB, or Node-RED?
8. **Data storage** — live only, CSV log, SQLite, or a time-series DB?
9. **Power** — USB only, or battery + deep sleep later?
10. **Schematic tool** — KiCad, Fritzing, or hand-drawn scans?
