-- SQLite schema for the readings the sensor nodes publish over MQTT.
-- One table per MQTT topic (docs/protocol.md), plus a lookup of room names.
-- Times are the laptop's arrival time in Unix milliseconds, UTC.
-- Applied by envnet_db.connect(); every statement is safe to run again.

CREATE TABLE IF NOT EXISTS nodes (
    node_id  TEXT PRIMARY KEY,               -- 'node1'
    room     TEXT NOT NULL,                  -- 'Kitchen'; starts as the node ID
    notes    TEXT
);

-- envnet/<node>/telemetry, every 10 s
CREATE TABLE IF NOT EXISTS telemetry (
    id            INTEGER PRIMARY KEY,
    received_at   INTEGER NOT NULL,
    node_id       TEXT    NOT NULL REFERENCES nodes(node_id),
    seq           INTEGER NOT NULL,
    uptime_ms     INTEGER NOT NULL,
    temp_c        REAL,                      -- NULL if the BME280 did not answer
    rh_pct        REAL,
    pressure_hpa  REAL,
    light_mv      INTEGER,
    motion        INTEGER NOT NULL CHECK (motion IN (0, 1)),
    rssi_dbm      INTEGER
);
CREATE INDEX IF NOT EXISTS telemetry_node_time ON telemetry (node_id, received_at);

-- envnet/<node>/motion, each time the PIR output changes
CREATE TABLE IF NOT EXISTS motion_events (
    id           INTEGER PRIMARY KEY,
    received_at  INTEGER NOT NULL,
    node_id      TEXT    NOT NULL REFERENCES nodes(node_id),
    seq          INTEGER NOT NULL,
    uptime_ms    INTEGER NOT NULL,
    motion       INTEGER NOT NULL CHECK (motion IN (0, 1))
);
CREATE INDEX IF NOT EXISTS motion_node_time ON motion_events (node_id, received_at);

-- envnet/<node>/status, on connect and from the broker's last will
CREATE TABLE IF NOT EXISTS status_events (
    id           INTEGER PRIMARY KEY,
    received_at  INTEGER NOT NULL,
    node_id      TEXT    NOT NULL REFERENCES nodes(node_id),
    status       TEXT    NOT NULL CHECK (status IN ('online', 'offline'))
);
CREATE INDEX IF NOT EXISTS status_node_time ON status_events (node_id, received_at);
