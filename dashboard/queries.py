"""Read-only queries the dashboard runs against the SQLite database.

Each function takes an open connection and returns a pandas DataFrame, with
times as timezone-aware local datetimes. Kept apart from app.py so they can be
tested without Streamlit.
"""

import sqlite3
from datetime import datetime

import pandas as pd

LOCAL_TZ = datetime.now().astimezone().tzinfo


def to_local(ms: pd.Series) -> pd.Series:
    return pd.to_datetime(ms, unit="ms", utc=True).dt.tz_convert(LOCAL_TZ)


def nodes(conn: sqlite3.Connection) -> pd.DataFrame:
    return pd.read_sql("SELECT node_id, room FROM nodes ORDER BY node_id", conn)


def latest(conn: sqlite3.Connection, now_ms: int) -> pd.DataFrame:
    """One row per node: newest telemetry, current status, recent motion."""
    df = pd.read_sql(
        """
        SELECT n.node_id, n.room,
               t.received_at, t.temp_c, t.rh_pct, t.pressure_hpa, t.light_mv,
               t.rssi_dbm, t.motion AS motion_in_reading,
               (SELECT status FROM status_events s WHERE s.node_id = n.node_id
                 ORDER BY received_at DESC, id DESC LIMIT 1) AS status,
               (SELECT motion FROM motion_events m WHERE m.node_id = n.node_id
                 ORDER BY received_at DESC, id DESC LIMIT 1) AS motion_now
        FROM nodes n
        LEFT JOIN telemetry t ON t.id = (
            SELECT id FROM telemetry WHERE node_id = n.node_id
            ORDER BY received_at DESC, id DESC LIMIT 1)
        ORDER BY n.node_id
        """,
        conn,
    )
    df["age_s"] = (now_ms - df["received_at"]) / 1000
    return df


def history(conn: sqlite3.Connection, since_ms: int, bucket_s: int = 0) -> pd.DataFrame:
    """Telemetry since a time, averaged into buckets of bucket_s seconds if > 0."""
    if bucket_s > 0:
        b = bucket_s * 1000
        sql = f"""
            SELECT (received_at / {b}) * {b} AS received_at, t.node_id, n.room,
                   AVG(temp_c) AS temp_c, AVG(rh_pct) AS rh_pct,
                   AVG(pressure_hpa) AS pressure_hpa, AVG(light_mv) AS light_mv,
                   MAX(motion) AS motion, AVG(rssi_dbm) AS rssi_dbm
            FROM telemetry t JOIN nodes n USING (node_id)
            WHERE received_at >= ?
            GROUP BY 1, t.node_id ORDER BY 1
        """
    else:
        sql = """
            SELECT received_at, t.node_id, n.room, seq, temp_c, rh_pct,
                   pressure_hpa, light_mv, motion, rssi_dbm
            FROM telemetry t JOIN nodes n USING (node_id)
            WHERE received_at >= ? ORDER BY received_at
        """
    df = pd.read_sql(sql, conn, params=(since_ms,))
    df["time"] = to_local(df["received_at"])
    return df


def motion_events(conn: sqlite3.Connection, since_ms: int) -> pd.DataFrame:
    df = pd.read_sql(
        """SELECT received_at, m.node_id, n.room, motion
           FROM motion_events m JOIN nodes n USING (node_id)
           WHERE received_at >= ? ORDER BY received_at""",
        conn,
        params=(since_ms,),
    )
    df["time"] = to_local(df["received_at"])
    return df


def status_events(conn: sqlite3.Connection, since_ms: int) -> pd.DataFrame:
    df = pd.read_sql(
        """SELECT received_at, s.node_id, n.room, status
           FROM status_events s JOIN nodes n USING (node_id)
           WHERE received_at >= ? ORDER BY received_at""",
        conn,
        params=(since_ms,),
    )
    df["time"] = to_local(df["received_at"])
    return df


def link_health(conn: sqlite3.Connection, since_ms: int) -> pd.DataFrame:
    """Per node: messages received, messages lost and reboots since a time.

    seq is shared by telemetry and motion messages (docs/protocol.md), so both
    tables are combined. A jump of more than 1 means lost messages; a drop
    means the node rebooted and started again from 0.
    """
    return pd.read_sql(
        """
        WITH msgs AS (
            SELECT node_id, received_at, seq FROM telemetry WHERE received_at >= :since
            UNION ALL
            SELECT node_id, received_at, seq FROM motion_events WHERE received_at >= :since
        ),
        steps AS (
            SELECT node_id, seq,
                   seq - LAG(seq) OVER (PARTITION BY node_id ORDER BY received_at, seq) AS step
            FROM msgs
        )
        SELECT n.node_id, n.room,
               COUNT(s.seq) AS received,
               COALESCE(SUM(CASE WHEN s.step > 1 THEN s.step - 1 ELSE 0 END), 0) AS lost,
               COALESCE(SUM(CASE WHEN s.step < 0 THEN 1 ELSE 0 END), 0) AS reboots
        FROM nodes n LEFT JOIN steps s USING (node_id)
        GROUP BY n.node_id ORDER BY n.node_id
        """,
        conn,
        params={"since": since_ms},
    )
