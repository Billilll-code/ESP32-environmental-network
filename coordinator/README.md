# coordinator

Runs on the laptop. It is made of two parts:

1. **Mosquitto**, the MQTT broker that the three sensor nodes publish to.
2. **`ingest.py`**, which subscribes to the broker and writes every message into
   a SQLite database. The dashboard ([dashboard/](../dashboard/)) only reads that
   database.

Topics and message format: [docs/protocol.md](../docs/protocol.md).

## Files

| File | Purpose |
|---|---|
| `mosquitto.conf` | Broker config: listens on port 1883 on the LAN |
| `ingest.py` | Stores every message in SQLite, stamped with the laptop's time (UTC) |
| `schema.sql` | Database tables: `nodes`, `telemetry`, `motion_events`, `status_events` |
| `envnet_db.py` | Opens the database (shared with the dashboard) and picks its location |
| `set_room.py` | Names the room a node is in, as shown on the dashboard |
| `fake_nodes.py` | Simulates the sensor nodes, for testing without hardware |
| `mqtt_listen.py` | Prints every message from the nodes; use it to test the setup |
| `requirements.txt` | Python packages (`paho-mqtt`) |

## Storing readings

```powershell
python ingest.py                 # keep running whenever the nodes are on
python fake_nodes.py             # optional: simulated node1..node3
python set_room.py node1 Kitchen # name the rooms (run without arguments to list them)
python set_room.py --remove node3 # delete a node and all its readings
```

The database lives outside the repository by default, because OneDrive or
Dropbox can corrupt a SQLite file while it is being written:

| System | Default location |
|---|---|
| Windows | `%LOCALAPPDATA%\envnet\envnet.db` |
| macOS / Linux | `~/.local/share/envnet/envnet.db` |

Set the `ENVNET_DB` environment variable (or pass `--db`) to use another file.
Open it with [DB Browser for SQLite](https://sqlitebrowser.org/) to look around.
A message that does not match [docs/protocol.md](../docs/protocol.md) is logged
and skipped, so one faulty node cannot stop ingest. A node ID seen for the first
time is added with its ID as the room name.

`start-demo.bat` keeps simulated readings in a separate database (`demo.db` next
to `envnet.db`), and `fake_nodes.py` clears its retained status from the broker
when it stops, so simulated nodes never show up in the real data.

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
