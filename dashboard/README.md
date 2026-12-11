# dashboard

Streamlit dashboard that shows the readings from each node (room). It reads the
SQLite database that [coordinator/ingest.py](../coordinator/ingest.py) writes and
never talks to MQTT itself, so readings are stored even while the dashboard is
closed. Framework comparison: [research/dashboard-frameworks.md](../research/dashboard-frameworks.md).

## Running it

From the repository root, with `ingest.py` running:

```
pip install -r dashboard/requirements.txt
streamlit run dashboard/app.py
```

Then open <http://localhost:8501>. To try it without hardware, also run
`python coordinator/fake_nodes.py`.

## Pages

| Page | Shows |
|---|---|
| Live | One card for each node heard from in the last 15 minutes (three to a row): temperature, humidity, pressure, light, motion, online/offline, time since the last reading. Refreshes every 2 s |
| History | Charts of each quantity over 1 hour, 6 hours, 24 hours or 7 days, rooms overlaid, motion underneath, and a CSV download. Ranges over 1 hour are averaged per minute or per 10 minutes |
| Health | Messages received and lost (gaps in `seq`), reboots, online/offline changes and Wi-Fi signal over the last 24 hours |

With a BMP280 (no humidity sensor) humidity shows as "–" and its chart is left out.
Nodes not heard from for 15 minutes are listed under the cards instead, and a
toggle shows them anyway. Delete a node for good with
`python coordinator/set_room.py --remove node2`.
A node shows as *silent* when it is online but has sent no reading for 30 s.

## Files

| File | Purpose |
|---|---|
| `app.py` | The Streamlit app |
| `queries.py` | The SQL queries, kept apart so they can be tested without Streamlit |
| `requirements.txt` | Python packages (`streamlit`, `pandas`) |

Room names come from the database's `nodes` table, not the firmware; set them
with `python coordinator/set_room.py node1 Kitchen`.
