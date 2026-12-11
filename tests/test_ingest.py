"""Tests for coordinator/ingest.py and dashboard/queries.py, using recorded messages.

Run from the repository root:
    pip install -r coordinator/requirements.txt -r dashboard/requirements.txt pytest
    pytest tests
"""

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "coordinator"))
sys.path.insert(0, str(ROOT / "dashboard"))

import envnet_db  # noqa: E402
import ingest  # noqa: E402
import queries  # noqa: E402

T0 = 1_764_460_800_000  # a fixed arrival time, ms


def telemetry(seq, **fields):
    body = {"node": "node1", "seq": seq, "uptime_ms": 1000 * seq, "temp_c": 22.41,
            "rh_pct": 48.2, "pressure_hpa": 1013.6, "light_mv": 1874,
            "motion": False, "rssi_dbm": -61}
    body.update(fields)
    return json.dumps(body).encode()


@pytest.fixture
def conn(tmp_path):
    c = envnet_db.connect(tmp_path / "test.db")
    yield c
    c.close()


def test_telemetry_row_matches_payload(conn):
    assert ingest.handle_message(conn, "envnet/node1/telemetry", telemetry(42, motion=True), T0) == "telemetry"
    row = conn.execute("SELECT * FROM telemetry").fetchone()
    assert (row["received_at"], row["node_id"], row["seq"], row["temp_c"], row["motion"]) == (T0, "node1", 42, 22.41, 1)


def test_unknown_node_is_added_with_its_id_as_room(conn):
    ingest.handle_message(conn, "envnet/node7/status", b"online", T0)
    assert conn.execute("SELECT room FROM nodes WHERE node_id = 'node7'").fetchone()["room"] == "node7"


def test_null_sensor_values_are_stored_as_null(conn):
    ingest.handle_message(conn, "envnet/node1/telemetry",
                          telemetry(1, temp_c=None, rh_pct=None, pressure_hpa=None), T0)
    row = conn.execute("SELECT temp_c, rh_pct, pressure_hpa FROM telemetry").fetchone()
    assert tuple(row) == (None, None, None)


def test_motion_and_status_go_to_their_tables(conn):
    motion = json.dumps({"node": "node1", "seq": 3, "uptime_ms": 3000, "motion": True}).encode()
    assert ingest.handle_message(conn, "envnet/node1/motion", motion, T0) == "motion_events"
    assert ingest.handle_message(conn, "envnet/node1/status", b"offline", T0) == "status_events"
    assert conn.execute("SELECT COUNT(*) FROM motion_events").fetchone()[0] == 1
    assert conn.execute("SELECT status FROM status_events").fetchone()[0] == "offline"


@pytest.mark.parametrize("topic,payload", [
    ("envnet/node1/telemetry", b"not json"),
    ("envnet/node1/telemetry", b'{"node": "node1"}'),       # no seq
    ("envnet/node1/status", b"maybe"),
    ("envnet/node1/unknown", b"{}"),
    ("other/node1/telemetry", telemetry(1)),
    ("envnet/node1", b"online"),
])
def test_bad_messages_are_skipped_without_writing(conn, topic, payload):
    assert ingest.handle_message(conn, topic, payload, T0).startswith("skipped")
    assert conn.execute("SELECT COUNT(*) FROM telemetry").fetchone()[0] == 0
    assert conn.execute("SELECT COUNT(*) FROM status_events").fetchone()[0] == 0


def test_link_health_counts_lost_messages_and_reboots(conn):
    # seq 0..4 with 2 missing, then a reboot back to 0, then 1
    for i, seq in enumerate([0, 1, 3, 4, 0, 1]):
        ingest.handle_message(conn, "envnet/node1/telemetry", telemetry(seq), T0 + i * 10_000)
    h = queries.link_health(conn, T0).set_index("node_id").loc["node1"]
    assert (h["received"], h["lost"], h["reboots"]) == (6, 1, 1)


def test_link_health_combines_telemetry_and_motion_seq(conn):
    ingest.handle_message(conn, "envnet/node1/telemetry", telemetry(0), T0)
    motion = json.dumps({"node": "node1", "seq": 1, "uptime_ms": 1500, "motion": True}).encode()
    ingest.handle_message(conn, "envnet/node1/motion", motion, T0 + 1500)
    ingest.handle_message(conn, "envnet/node1/telemetry", telemetry(2), T0 + 10_000)
    assert queries.link_health(conn, T0)["lost"].iloc[0] == 0


def test_latest_shows_newest_reading_and_status(conn):
    ingest.handle_message(conn, "envnet/node1/status", b"online", T0)
    ingest.handle_message(conn, "envnet/node1/telemetry", telemetry(0, temp_c=20.0), T0)
    ingest.handle_message(conn, "envnet/node1/telemetry", telemetry(1, temp_c=21.0), T0 + 10_000)
    row = queries.latest(conn, T0 + 15_000).iloc[0]
    assert (row["temp_c"], row["status"], row["age_s"]) == (21.0, "online", 5.0)


def test_history_buckets_average_readings(conn):
    ingest.handle_message(conn, "envnet/node1/telemetry", telemetry(0, temp_c=20.0), T0)
    ingest.handle_message(conn, "envnet/node1/telemetry", telemetry(1, temp_c=22.0), T0 + 10_000)
    df = queries.history(conn, T0, bucket_s=60)
    assert len(df) == 1 and df["temp_c"].iloc[0] == pytest.approx(21.0)


def test_retained_status_is_not_stored_twice(conn):
    ingest.handle_message(conn, "envnet/node1/status", b"online", T0)
    assert ingest.handle_message(conn, "envnet/node1/status", b"online", T0 + 1, retained=True) == "skipped: retained duplicate"
    assert ingest.handle_message(conn, "envnet/node1/status", b"offline", T0 + 2, retained=True) == "status_events"
    assert conn.execute("SELECT COUNT(*) FROM status_events").fetchone()[0] == 2


def test_empty_retained_clear_is_skipped(conn):
    assert ingest.handle_message(conn, "envnet/node1/status", b"", T0, retained=True).startswith("skipped")
