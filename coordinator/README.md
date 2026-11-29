# coordinator

Runs on the laptop. It is made of two parts:

1. **Mosquitto**, the MQTT broker that the three sensor nodes publish to.
2. **Python code** that subscribes to the broker and passes readings to storage
   and the dashboard. Not written yet: storage is not decided (SQLite is the
   leading option, see [docs/open-questions.md](../docs/open-questions.md)).

Topics and message format: [docs/protocol.md](../docs/protocol.md).

## Files

| File | Purpose |
|---|---|
| `mosquitto.conf` | Broker config: listens on port 1883 on the LAN |
| `mqtt_listen.py` | Prints every message from the nodes; use it to test the setup |
| `requirements.txt` | Python packages (`paho-mqtt`) |

## Setting up the broker (Windows)

1. **Install Mosquitto** from <https://mosquitto.org/download/> (Windows
   64-bit installer). The installer also registers a Windows service, which
   uses the default config and only listens on localhost. Either stop that
   service (Services → Mosquitto Broker → Stop) and run Mosquitto by hand as in
   step 3, or point the service at this config.
2. **Allow port 1883 through Windows Firewall.** In an administrator PowerShell:
   ```powershell
   New-NetFirewallRule -DisplayName "Mosquitto MQTT" -Direction Inbound -Protocol TCP -LocalPort 1883 -Action Allow -Profile Private
   ```
   Make sure the Wi-Fi network is set to *Private* in Windows settings, or the
   rule will not apply.
3. **Start the broker** from this folder:
   ```powershell
   & "C:\Program Files\mosquitto\mosquitto.exe" -c mosquitto.conf -v
   ```
   `-v` prints each connection, which helps while testing.
4. **Give the laptop a fixed IP address.** The nodes connect to the broker by
   IP address, so it must not change. The most reliable way is a DHCP
   reservation in the router's settings for the laptop's Wi-Fi adapter. Find the
   current address with `ipconfig` (IPv4 Address under the Wi-Fi adapter), and
   put it in `MQTT_HOST` in each node's `secrets.h`.
5. **Test it.** In a second terminal:
   ```powershell
   pip install -r requirements.txt
   python mqtt_listen.py
   ```
   Then publish a test message from a third terminal:
   ```powershell
   & "C:\Program Files\mosquitto\mosquitto_pub.exe" -h localhost -t envnet/test/status -m online
   ```
   The listener should print it. When a node is flashed and running, its
   `status` and `telemetry` messages appear the same way.

## Troubleshooting

| Symptom | Likely cause |
|---|---|
| Node prints `MQTT connect failed, state -2` | Wrong `MQTT_HOST`, broker not running, firewall blocking 1883, or the broker is still in localhost-only mode (check that `-c mosquitto.conf` was used) |
| Node prints `state 5` | Broker requires a password; set `MQTT_USER` / `MQTT_PASSWORD` in `secrets.h` |
| `mqtt_listen.py` works on the laptop but nodes cannot connect | Firewall, or the laptop and nodes are on different networks (for example a guest Wi-Fi) |
