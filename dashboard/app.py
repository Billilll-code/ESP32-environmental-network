"""Streamlit dashboard for the sensor network.

Reads the SQLite database that coordinator/ingest.py writes; it never talks to
MQTT itself. Three pages: Live, History and Health.

Usage (from the repository root):
    pip install -r dashboard/requirements.txt
    streamlit run dashboard/app.py
Then open http://localhost:8501. Set ENVNET_DB to read a database other than
the default (see coordinator/envnet_db.py).
"""

import sys
import time
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "coordinator"))
import envnet_db  # noqa: E402
import queries  # noqa: E402

REFRESH_S = 2
STALE_S = 30  # no reading for this long: show the node as silent
ACTIVE_S = 15 * 60  # nodes not heard from for this long get no card
CARDS_PER_ROW = 3

QUANTITIES = {
    "temp_c": "Temperature (°C)",
    "rh_pct": "Humidity (% RH)",
    "pressure_hpa": "Pressure (hPa)",
    "light_mv": "Light (mV at the LDR divider)",
}
RANGES = {  # label: (seconds back, averaging bucket in seconds)
    "1 hour": (3600, 0),
    "6 hours": (6 * 3600, 60),
    "24 hours": (24 * 3600, 60),
    "7 days": (7 * 24 * 3600, 600),
}


def now_ms() -> int:
    return int(time.time() * 1000)


def open_db():
    try:
        return envnet_db.connect(read_only=True)
    except FileNotFoundError as err:
        st.error(str(err))
        st.stop()


@st.fragment(run_every=REFRESH_S)
def live_cards(show_all: bool):
    conn = open_db()
    df = queries.latest(conn, now_ms())
    conn.close()
    if df.empty:
        st.info("No nodes yet. Start ingest.py, then power a node or run fake_nodes.py.")
        return

    # One card per node that sent a reading recently. Nodes seen only long ago
    # (a board that was retired, or a test) are listed, not shown. Telemetry
    # arrives every 10 s, so a working node is always well inside this window.
    active = df["age_s"] <= ACTIVE_S
    shown = df if show_all else df[active]
    hidden = df[~active]
    st.caption(f"{int(active.sum())} of {len(df)} known node(s) active.")
    if shown.empty:
        st.info("No node has sent anything in the last 15 minutes. Is ingest.py running and are the nodes powered?")
    rows = [shown.iloc[i:i + CARDS_PER_ROW] for i in range(0, len(shown), CARDS_PER_ROW)]
    for chunk in rows:
        for col, row in zip(st.columns(CARDS_PER_ROW), chunk.itertuples()):
            node_card(col, row)
    if not show_all and not hidden.empty:
        names = ", ".join(r.node_id if r.room == r.node_id else f"{r.room} ({r.node_id})"
                          for r in hidden.itertuples())
        st.caption(f"Not seen in the last 15 minutes: {names}. "
                   "Remove one for good with `python coordinator/set_room.py --remove <node_id>`.")


def node_card(col, row):
    with col.container(border=True):
        online = row.status == "online"
        stale = pd.isna(row.age_s) or row.age_s > STALE_S
        badge = "🟢 online" if online and not stale else ("🟠 silent" if online else "🔴 offline")
        st.subheader(row.room)
        st.caption(f"{row.node_id} · {badge}")
        st.metric("Temperature", fmt(row.temp_c, "{:.1f} °C"))
        st.metric("Humidity", fmt(row.rh_pct, "{:.0f} % RH"))
        st.metric("Pressure", fmt(row.pressure_hpa, "{:.1f} hPa"))
        st.metric("Light", fmt(row.light_mv, "{:.0f} mV"))
        if online and not stale:
            st.markdown("**Motion now**" if row.motion_now == 1 else "No motion")
        else:
            st.markdown("Motion unknown")
        age = "never" if pd.isna(row.age_s) else f"{row.age_s:.0f} s ago"
        st.caption(f"Last reading {age} · Wi-Fi {fmt(row.rssi_dbm, '{:.0f} dBm')}")


def line_chart(df: pd.DataFrame, column: str, title: str):
    """Rooms as coloured lines; unlike st.line_chart the y axis need not start at 0."""
    chart = (
        alt.Chart(df)
        .mark_line(point=len(df) < 50)
        .encode(
            x=alt.X("time:T", title=None),
            y=alt.Y(f"{column}:Q", title=title, scale=alt.Scale(zero=False)),
            color=alt.Color("room:N", title="Room"),
            tooltip=[alt.Tooltip("time:T", format="%a %H:%M:%S"), "room:N",
                     alt.Tooltip(f"{column}:Q", format=".1f")],
        )
        .interactive(bind_y=False)
    )
    st.altair_chart(chart, use_container_width=True)


def fmt(value, pattern: str) -> str:
    return "–" if value is None or pd.isna(value) else pattern.format(value)


def live_page():
    st.title("Live")
    show_all = st.toggle("Show nodes not seen recently", value=False)
    st.caption(f"Refreshes every {REFRESH_S} s.")
    live_cards(show_all)


def history_page():
    st.title("History")
    label = st.segmented_control("Range", list(RANGES), default="1 hour") or "1 hour"
    back_s, bucket_s = RANGES[label]
    since = now_ms() - back_s * 1000

    conn = open_db()
    df = queries.history(conn, since, bucket_s)
    motion = queries.motion_events(conn, since)
    conn.close()
    if df.empty:
        st.info("No readings in this range.")
        return
    if bucket_s:
        st.caption(f"Averaged over {bucket_s // 60}-minute steps.")

    for column, title in QUANTITIES.items():
        st.subheader(title)
        if df[column].isna().all():
            st.caption("No readings in this range. A BMP280 has no humidity sensor."
                       if column == "rh_pct" else "No readings in this range.")
        else:
            line_chart(df, column, title)

    st.subheader("Motion")
    starts = motion[motion["motion"] == 1]
    if starts.empty:
        st.caption("No motion in this range.")
    else:
        st.scatter_chart(starts, x="time", y="room", x_label="", y_label="")

    st.download_button(
        "Download readings as CSV",
        df.drop(columns=["received_at"]).to_csv(index=False),
        file_name=f"envnet-{label.replace(' ', '')}.csv",
        mime="text/csv",
    )


def health_page():
    st.title("Health")
    st.caption("Last 24 hours.")
    since = now_ms() - 24 * 3600 * 1000

    conn = open_db()
    links = queries.link_health(conn, since)
    status = queries.status_events(conn, since)
    rssi = queries.history(conn, since, 60)
    conn.close()

    st.subheader("Messages")
    links = links[links["received"] > 0]  # only nodes heard from in this window
    links["lost %"] = (100 * links["lost"] / (links["received"] + links["lost"]).where(lambda s: s > 0)).round(1)
    st.dataframe(
        links.rename(columns={"node_id": "node"}),
        hide_index=True,
        column_config={
            "lost": st.column_config.NumberColumn(help="Gaps in seq"),
            "reboots": st.column_config.NumberColumn(help="seq dropped back towards 0"),
        },
    )

    st.subheader("Online and offline")
    if status.empty:
        st.caption("No status changes in the last 24 hours.")
    else:
        st.dataframe(
            status[["time", "room", "node_id", "status"]].iloc[::-1],
            hide_index=True,
            column_config={"time": st.column_config.DatetimeColumn(format="ddd HH:mm:ss")},
        )

    st.subheader("Wi-Fi signal (dBm)")
    if not rssi.empty:
        line_chart(rssi, "rssi_dbm", "dBm")


st.set_page_config(page_title="Environmental network", page_icon="🌡️", layout="wide")
page = st.navigation([
    st.Page(live_page, title="Live", icon="📡", default=True),
    st.Page(history_page, title="History", icon="📈", url_path="history"),
    st.Page(health_page, title="Health", icon="🩺", url_path="health"),
])
page.run()
