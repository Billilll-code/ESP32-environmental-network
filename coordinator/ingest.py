"""Store every message the sensor nodes publish in the SQLite database.

Subscribes to envnet/# on the Mosquitto broker, stamps each message with the
laptop's time (UTC) and writes one row per message. Keep it running whenever
the nodes are on; the dashboard only reads the database.

Usage:
    pip install -r requirements.txt
    python ingest.py                     # broker on this laptop
    python ingest.py --host 192.168.1.50 --db C:\\data\\envnet.db

Topics and payloads: docs/protocol.md. Schema: schema.sql.
"""

import argparse
import json
import logging
import sqlite3
import time

import paho.mqtt.client as mqtt

import envnet_db

TOPIC = "envnet/#"
log = logging.getLogger("ingest")


def now_ms() -> int:
    return int(time.time() * 1000)


def ensure_node(conn: sqlite3.Connection, node_id: str) -> None:
    """Add a node seen for the first time, with its ID as the room name."""
    conn.execute(
        "INSERT OR IGNORE INTO nodes (node_id, room) VALUES (?, ?)", (node_id, node_id)
    )


def handle_message(conn: sqlite3.Connection, topic: str, payload: bytes, received_at: int,
                   retained: bool = False) -> str:
    """Write one MQTT message to the database.

    Returns the table written to, or a reason the message was skipped.
    Bad messages are logged and skipped so one faulty node cannot stop ingest.
    retained is True for a status the broker replays on (re)connect; it is
    stored only if it differs from the last status stored for that node.
    """
    parts = topic.split("/")
    if len(parts) != 3 or parts[0] != "envnet" or not parts[1]:
        return "skipped: unknown topic"
    node_id, kind = parts[1], parts[2]
    text = payload.decode("utf-8", errors="replace").strip()

    try:
        if kind == "status":
            if text not in ("online", "offline"):
                return "skipped: bad status"  # also an empty retained-clear message
            if retained:
                last = conn.execute(
                    "SELECT status FROM status_events WHERE node_id = ? "
                    "ORDER BY received_at DESC, id DESC LIMIT 1", (node_id,)).fetchone()
                if last and last[0] == text:
                    return "skipped: retained duplicate"
            ensure_node(conn, node_id)
            conn.execute(
                "INSERT INTO status_events (received_at, node_id, status) VALUES (?, ?, ?)",
                (received_at, node_id, text),
            )
            table = "status_events"

        elif kind == "telemetry":
            body = json.loads(text)
            ensure_node(conn, node_id)
            conn.execute(
                """INSERT INTO telemetry (received_at, node_id, seq, uptime_ms, temp_c,
                       rh_pct, pressure_hpa, light_mv, motion, rssi_dbm)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    received_at,
                    node_id,
                    int(body["seq"]),
                    int(body["uptime_ms"]),
                    body.get("temp_c"),
                    body.get("rh_pct"),
                    body.get("pressure_hpa"),
                    body.get("light_mv"),
                    1 if body.get("motion") else 0,
                    body.get("rssi_dbm"),
                ),
            )
            table = "telemetry"

        elif kind == "motion":
            body = json.loads(text)
            ensure_node(conn, node_id)
            conn.execute(
                """INSERT INTO motion_events (received_at, node_id, seq, uptime_ms, motion)
                   VALUES (?, ?, ?, ?, ?)""",
                (received_at, node_id, int(body["seq"]), int(body["uptime_ms"]),
                 1 if body["motion"] else 0),
            )
            table = "motion_events"

        else:
            return "skipped: unknown topic"

    except (json.JSONDecodeError, KeyError, TypeError, ValueError, sqlite3.IntegrityError) as err:
        conn.rollback()
        log.warning("Skipped %s: %s (%s)", topic, text[:200], err)
        return "skipped: bad payload"

    conn.commit()
    return table


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--host", default="localhost", help="MQTT broker address")
    parser.add_argument("--port", type=int, default=1883)
    parser.add_argument("--db", help="database file (default: see envnet_db.py)")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    db_path = args.db or envnet_db.default_db_path()
    conn = envnet_db.connect(db_path)
    log.info("Writing to %s", db_path)

    def on_connect(client, userdata, flags, reason_code, properties):
        if reason_code.is_failure:
            log.error("Connect failed: %s", reason_code)
            return
        log.info("Connected to %s:%d, subscribing to %s", args.host, args.port, TOPIC)
        client.subscribe(TOPIC)

    def on_message(client, userdata, msg):
        result = handle_message(conn, msg.topic, msg.payload, now_ms(), retained=msg.retain)
        log.debug("%s -> %s", msg.topic, result)

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="envnet-ingest")
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(args.host, args.port, keepalive=60)
    try:
        client.loop_forever(retry_first_connection=True)
    except KeyboardInterrupt:
        pass
    finally:
        conn.close()


if __name__ == "__main__":
    main()
