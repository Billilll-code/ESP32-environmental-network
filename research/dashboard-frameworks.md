# Dashboard frameworks: what to build the dashboard with

**Question:** Which framework should the Python dashboard be built with, so it can show live readings, history charts and network health from the SQLite database?
**Date:** 2026-11-30
**Author:** Julian

Written so that someone without a technical background can follow it. Words in
*italics* the first time they appear are explained in the [Glossary](#glossary)
at the end.

## Summary

Five realistic options were compared: **Streamlit**, **Dash**, **NiceGUI**,
**Flask or FastAPI with a hand-written web page**, and **Grafana**. All of them
can read the same SQLite file, so the choice affects only the dashboard, not the
nodes, the broker or the database. **Streamlit is recommended**: it is pure
Python, gives a working page in about 50 lines, and refreshing every 1 to 2
seconds is fast enough for this project. **NiceGUI** is the best alternative if
motion has to appear instantly, and **Dash** if finer control of the layout
becomes important.

## Background: what the dashboard has to do

The dashboard sits at the end of the chain. The nodes publish readings over MQTT,
a small *ingest service* on the laptop writes every message into SQLite, and the
dashboard only reads from that database (see
[database-options.md](database-options.md) and
[docs/protocol.md](../docs/protocol.md)).

```
 [Node 1] [Node 2] [Node 3]
      \      |      /
       Wi-Fi + MQTT
             |
 Laptop: [ Mosquitto broker ]
             |
       [ ingest service ] ──writes──> [ SQLite ]
                                          |
                    [ Python dashboard ] <─reads──> [ Browser ]
```

It needs three pages:

| Page | Answers | Shows |
|---|---|---|
| Live | What is each room like right now? | A card per room: temperature, humidity, pressure, light, motion, online or offline, time since last reading |
| History | How did the rooms change? | Line charts over a chosen range (1 hour, 24 hours, 7 days), rooms overlaid, motion underneath |
| Health | Is the network working? | Lost messages, reboots, online/offline timeline, Wi-Fi signal |

### What matters when choosing

| Need | Why |
|---|---|
| Python only, if possible | The project is written in Python and C; the dashboard stack was decided as Python (decision 4 in [docs/decisions.md](../docs/decisions.md)) |
| Live updates | A reading arrives every 10 s per node; motion events arrive whenever the sensor changes |
| Charts over time | History and health are mostly line charts |
| Little setup | Runs on the laptop next to Mosquitto, shown in a browser |
| Easy to explain | Screenshots and a short explanation go into the project write-up |

**How fast is "live"?** There are two ways a web page can stay up to date:
- *Polling*: the page asks for new data every few seconds. Simple. A motion event
  shows up at most one refresh interval late (1 to 2 s here).
- *Push*: the server sends new data to the page the moment it has it, over a
  *WebSocket*. Motion shows up within a fraction of a second, but it takes more
  machinery.

Readings only arrive every 10 s, so polling every 1 to 2 s is enough for them.
Only motion benefits from push.

## Option 1: Streamlit

### What it is
Streamlit turns an ordinary Python script into a web page. Each line such as
`st.metric("Temperature", "22.4 °C")` or `st.line_chart(table)` adds an element to
the page. There is no HTML or JavaScript to write.

**Everyday comparison:** a slide show that rebuilds itself. Every time something
changes, the whole script runs again from the top and redraws the page.

### How it would look in this project
`dashboard/app.py` opens the SQLite file, runs a few queries and draws cards and
charts. A *fragment* (`@st.fragment(run_every=2)`) reruns just the Live section
every 2 seconds, so the cards stay current without reloading the whole page.
Started with `streamlit run dashboard/app.py`, then opened in the browser.

```python
import sqlite3, pandas as pd, streamlit as st

@st.fragment(run_every=2)
def live():
    db = sqlite3.connect(DB_PATH)
    latest = pd.read_sql("SELECT ... latest row per node ...", db)
    for _, row in latest.iterrows():
        st.metric(row.room, f"{row.temp_c:.1f} °C")

live()
```

### Pros
- **Fastest to build.** A first working page is about 50 lines of Python.
- **Pure Python.** Charts, tables, sliders, date pickers and multi-page apps are
  built in.
- **Large community.** Many tutorials and examples, including IoT dashboards.
- **Looks clean by default,** which suits screenshots in a write-up.

### Cons
- **Reruns the script on every change.** Fine at this size, but slow or heavy
  queries need caching (`st.cache_data`) to stay quick.
- **Polling only.** Motion appears up to one refresh interval late.
- **Limited layout control.** Columns, tabs and containers, but not
  pixel-precise layouts.
- **Awkward to run an MQTT client inside it,** because of the rerun model. Not a
  problem here, since the ingest service handles MQTT and Streamlit only reads
  SQLite.

## Option 2: Dash (by Plotly)

### What it is
Dash builds web dashboards in Python from components (graphs, dropdowns,
tables) and *callbacks*: Python functions that run when an input changes and
update an output. Charts are Plotly charts, which can be zoomed and hovered.

**Everyday comparison:** a control panel wired up by hand. You place each dial
and switch, then connect wires saying "when this switch moves, update that
dial". More work, but you decide exactly how it behaves.

### How it would look in this project
`dashboard/app.py` defines the layout (cards, graphs, a range selector) and
callbacks that query SQLite. A `dcc.Interval` component fires every 2 seconds
and triggers the callback that refreshes the Live cards.

### Pros
- **More control** over layout and interaction than Streamlit, and only the
  parts that changed are updated.
- **Interactive charts** with zoom, pan and hover built in.
- **Scales to bigger apps** with many pages and inputs.
- **Mature and well documented,** with many examples.

### Cons
- **More code.** Layout and callbacks are written separately; the same page
  takes roughly two to three times the code of Streamlit.
- **Callbacks take time to learn,** especially when several inputs affect
  several outputs.
- **Polling by default** (`dcc.Interval`), like Streamlit. Newer versions add
  WebSocket callbacks for push, but they need a FastAPI or Quart server
  underneath, which adds setup.
- **Styling** often needs extra packages (such as Dash Bootstrap Components) or
  some CSS.

## Option 3: NiceGUI

### What it is
NiceGUI is a Python framework for web user interfaces. You create elements in
Python (`ui.label`, `ui.card`, `ui.echart`) and change them later; NiceGUI keeps
a live connection (a *WebSocket*) to the browser and sends each change at once.
It is built on FastAPI, Starlette and Uvicorn on the server and Vue/Quasar in the
browser, but you only write Python.

**Everyday comparison:** a scoreboard with a direct line to the operator. When
the score changes, the operator updates that one number and every screen shows
it immediately; nothing is rebuilt.

### How it would look in this project
`dashboard/app.py` builds the cards and charts once. A `ui.timer` checks SQLite
every second and updates only the values that changed. Because NiceGUI is
already a long-running server, it could also subscribe to the MQTT `motion`
topic directly and light up the motion indicator the instant a message arrives,
while still reading history from SQLite.

### Pros
- **True push updates.** Motion can show up instantly.
- **Pure Python,** with no rerun of the whole script; values are updated in
  place.
- **Good fit for live hardware projects;** it was designed with robotics and IoT
  in mind.
- **Flexible layout** (rows, columns, cards, tabs, dialogs).

### Cons
- **Smaller community** than Streamlit or Dash, so fewer tutorials and
  answered questions.
- **More to think about:** elements live on as objects, so the code has to keep
  track of what to update.
- **Changes quickly** between versions; some examples online are out of date.
- **Charting is less automatic** than Streamlit's `st.line_chart`; charts are
  configured through ECharts, Plotly or Matplotlib elements.

## Option 4: Flask or FastAPI with a hand-written web page

### What it is
*Flask* and *FastAPI* are Python web servers. The Python side answers requests
such as "latest readings" or "last hour of node 2" with JSON, and you write the
web page yourself in HTML and JavaScript, using a chart library such as
Chart.js. FastAPI can also push data over a WebSocket.

**Everyday comparison:** building the control panel from raw parts. Complete
freedom over every detail, but you cut and wire everything yourself.

### How it would look in this project
`dashboard/server.py` provides a few JSON endpoints and a WebSocket that
forwards motion events. `dashboard/static/index.html` and `app.js` draw the cards
and charts and update them as data arrives.

### Pros
- **Full control** over appearance and behaviour; can look like a finished
  product.
- **True push** with WebSockets, so motion appears instantly.
- **Separates data and display:** the same JSON endpoints could feed a phone app
  or another tool later.
- **Valuable skills** in web development.

### Cons
- **Two languages.** Most of the dashboard work is HTML, CSS and JavaScript,
  not Python.
- **Most work of all the options** to reach the same three pages.
- **More to debug:** server, browser and the connection between them.

## Option 5: Grafana

### What it is
Grafana is a free, ready-made dashboard tool. You install it, connect it to a
*data source* and build panels (graphs, gauges, tables) by clicking, with a
query per panel. SQLite works through a community *plugin*.

**Everyday comparison:** buying a finished instrument panel instead of building
one. It looks professional at once, but you can only arrange the instruments it
comes with.

### How it would look in this project
Grafana runs on the laptop as another service next to Mosquitto. Panels query the
SQLite file through the SQLite plugin and refresh every few seconds.

### Pros
- **No code.** Panels are built in the browser.
- **Polished time-series charts,** alerts, and automatic refresh are built in.
- **Widely used** for exactly this kind of sensor monitoring.

### Cons
- **Not Python,** which goes against decision 4 and gives less to explain about
  how the dashboard works.
- **Another program to install and keep running** on the laptop.
- **SQLite needs a community plugin;** Grafana works best with time-series
  databases such as InfluxDB.
- **Hard to customise** beyond what its panels offer.

## Other options briefly considered

- **Panel (HoloViz).** Another Python dashboard library, strong for scientific
  plots and notebooks. Capable, but smaller community than Streamlit or Dash and
  no clear advantage here.
- **Jupyter notebook.** Good for analysing exported data later, not for a
  dashboard that runs all the time.
- **Desktop window (Tkinter or PyQt with Matplotlib).** Works without a browser,
  but only on the laptop itself, more code for layout, and dated look.

## Options compared

| | Streamlit | Dash | NiceGUI | Flask / FastAPI + web page | Grafana |
|---|---|---|---|---|---|
| Languages | Python | Python | Python | Python + HTML/CSS/JavaScript | None (configuration) |
| Live updates | Polling (1 to 2 s) | Polling (`dcc.Interval`); push possible with extra setup | Push (WebSocket) | Push (WebSocket) | Polling (down to about 5 s by default) |
| Code for the three pages (rough) | Smallest | 2 to 3 times Streamlit | 1.5 to 2 times Streamlit | Most | None |
| Learning curve | Low | Medium | Medium | High | Low to medium |
| Layout control | Limited | Good | Good | Full | Limited to panels |
| Charts | Built in, plus Plotly or Altair | Plotly, interactive | ECharts, Plotly, Matplotlib | Chart.js or similar | Built in, polished |
| Community and tutorials | Very large | Large | Smaller | Very large | Very large |
| Reads SQLite | Yes | Yes | Yes | Yes | Through a plugin |
| Extra program to run | No (it is the program) | No | No | No | Yes |
| Fits decision 4 (Python) | Yes | Yes | Yes | Partly | No |
| Fit for this project | **Best** | Good | Good if instant motion matters | Overkill | Poor fit |

## Recommendation

**Streamlit.** It reaches all three pages with the least code, stays entirely in
Python, and its 1 to 2 second refresh is well within what readings every 10
seconds need. Its main weakness, the full rerun, does not matter here because the
ingest service, not the dashboard, talks to MQTT.

**When to choose something else:**
- **NiceGUI** if motion has to appear instantly on screen, or the dashboard
  should also send commands back to the nodes later.
- **Dash** if the dashboard grows into many interactive pages and Streamlit's
  layout becomes a limit.
- **Flask or FastAPI + web page** if learning web development is a goal in
  itself, or a polished custom look matters more than build time.
- **Grafana** only if a no-code monitoring screen is preferred to a Python one.

Switching later is contained: the ingest service and the database stay the same,
so only `dashboard/` is rewritten, and the SQL queries carry over.

## Glossary

| Term | Meaning |
|---|---|
| **Callback** | In Dash, a Python function that runs when an input on the page changes and updates part of the page. |
| **Chart.js** | A popular JavaScript library for drawing charts in a web page. |
| **Dashboard** | A page that shows the current state and history of a system at a glance. |
| **Data source** | In Grafana, a connection to where the data is stored, such as a database. |
| **ECharts** | A JavaScript charting library that NiceGUI can use from Python. |
| **Endpoint** | A web address on a server that answers with data, such as `/api/latest`. |
| **FastAPI** | A modern Python web server framework, also able to push data over WebSockets. |
| **Flask** | A small, popular Python web server framework. |
| **Fragment** | In Streamlit, a part of the page that can rerun on its own, for example every 2 seconds, without rerunning the whole script. |
| **Ingest service** | The small Python program that receives every MQTT message and writes it into SQLite. |
| **JSON** | A text format for structured data, like `{"temp_c": 22.4}`. |
| **Plotly** | A charting library for interactive charts with zoom and hover; Dash is built on it. |
| **Plugin** | An add-on that gives a program a feature it does not have by itself. |
| **Polling** | A page asking the server for new data at a fixed interval. |
| **Push** | The server sending new data to the page as soon as it has it. |
| **SQLite** | The single-file database chosen for storing readings, see [database-options.md](database-options.md). |
| **WebSocket** | A connection between browser and server that stays open, so either side can send messages at any time. |

## Sources
- [Streamlit `st.fragment`](https://docs.streamlit.io/develop/api-reference/execution-flow/st.fragment): `run_every` reruns only the fragment at a set interval; also, `st.metric`, `st.line_chart`, `st.cache_data`
- [Streamlit on PyPI](https://pypi.org/project/streamlit/): version 1.67.0 as of 2026-11-30
- [Dash documentation: live updates](https://dash.plotly.com/live-updates): `dcc.Interval` (interval in ms), WebSocket callbacks need a FastAPI or Quart backend
- [Dash on PyPI](https://pypi.org/project/dash/): version 4.5.2, MIT licence
- [NiceGUI](https://nicegui.io) and [`ui.timer`](https://nicegui.io/documentation/timer): built on Vue/Quasar with FastAPI, Starlette and Uvicorn
- [NiceGUI on PyPI](https://pypi.org/project/nicegui/): version 4.1.0
- [Flask](https://flask.palletsprojects.com/) and [FastAPI WebSockets](https://fastapi.tiangolo.com/advanced/websockets/)
- [Chart.js](https://www.chartjs.org/)
- [Grafana documentation](https://grafana.com/docs/grafana/latest/) and [SQLite data source plugin](https://grafana.com/grafana/plugins/frser-sqlite-datasource/)
- [Panel (HoloViz)](https://panel.holoviz.org/)
