# Database options: where to keep the readings from the nodes

**Question:** Where should the laptop store the readings the three sensor nodes send, so the dashboard can show history and the data can be analysed later?
**Date:** 2026-11-29
**Author:** Julian

Written so that someone without a technical background can follow it. Words in
*italics* the first time they appear are explained in the [Glossary](#glossary)
at the end.

## Summary

Five realistic options were compared: **CSV files**, **SQLite**, **InfluxDB**,
**PostgreSQL with TimescaleDB**, and **MongoDB**. The amount of data in this
project is small (about 26,000 readings a day, a couple of megabytes), so every
option can cope with it; the real differences are how much setup they need and
how easy they make it to ask questions of the data. **SQLite is recommended**: it
is a single file, is already built into Python, needs nothing installed or kept
running, and lets the dashboard ask for "the last hour from node 2" with one line
of *SQL*. InfluxDB or TimescaleDB would only be worth the extra setup if the
project grew to many more nodes or needed a ready-made charting tool such as
Grafana.

## Background: what problem are we solving?

Each of the three *sensor nodes* sends one set of readings (temperature,
humidity, pressure, light, movement and signal strength) every 10 seconds, plus
an extra message whenever movement starts or stops. These arrive at the laptop
through the *MQTT broker* (see [transport-options.md](transport-options.md) and
[docs/protocol.md](../docs/protocol.md)).

Right now the readings are shown and then forgotten. To draw charts of the last
day, compare rooms, or hand the data to someone for analysis, the laptop has to
**write every reading down somewhere** as it arrives. That "somewhere" is the
*database*.

**Everyday comparison:** choosing how to keep a logbook. You could jot lines in a
notebook (simple, but slow to search), keep a well-organised filing cabinet
(a bit more structure, very quick to find things), or hire a records office
built specially for measurements over time (powerful, but you have to set it up
and keep it open).

### How big is the job?

| | Amount |
|---|---|
| Readings per node | 6 a minute (one every 10 s) |
| Readings per day, 3 nodes | about 25,900 |
| Readings per year | about 9.5 million |
| Size per day | about 2 MB (SQLite, measured with sample data) or 1.8 MB (CSV) |
| Size per year, if nothing is deleted | under 1 GB |

For comparison, a single phone photo is a few megabytes. This is a **small**
amount of data for any database, so speed and size do not decide the choice.

### Where the database fits

Whatever is chosen, it sits on the laptop next to the broker. A small Python
program (the *logger*, which could be part of the dashboard) subscribes to
`envnet/#` with paho-mqtt and writes each message into the database, stamped
with the laptop's time. The dashboard then reads from the database to draw its
charts.

```
 [Node 1] [Node 2] [Node 3]
      \      |      /
       Wi-Fi + MQTT
             |
 Laptop: [ Mosquitto broker ]
             |
       [ Python logger ] ──writes──> [ Database ]
                                          |
                    [ Python dashboard ] <─reads
```

## Option 1: CSV files

### What it is
A *CSV* file is a plain text file where each line is one reading and the values
are separated by commas. It is the format spreadsheets like Excel open directly.

```
time,node,seq,temp_c,rh_pct,pressure_hpa,light_mv,motion,rssi_dbm
2026-11-29T12:00:00,node1,42,22.41,48.2,1013.6,1874,1,-61
```

**Everyday comparison:** a notebook. You add a line at the bottom each time. Easy
to write, easy for anyone to read, but to find "every Tuesday afternoon reading
from the kitchen" you have to read the whole notebook.

### How it would look in this project
The logger appends one line per reading, perhaps one file per day
(`data/2026-11-29.csv`). The `data/` folder already ignores CSV files in git.
The dashboard reads the files with Python's `csv` module or the *pandas* library.

### Pros
- **Simplest possible.** Python's built-in `csv` module is all that is needed.
- **Opens anywhere:** Excel, Google Sheets, pandas, MATLAB, a text editor.
- **Easy to share and back up.** Copy the file and you are done.

### Cons
- **Slow to search as it grows.** Getting "the last hour from node 2" means
  reading the file from the start. Fine for a day, sluggish after months.
- **No protection against damage.** If the program crashes or the laptop loses
  power mid-write, the last line can be half-written.
- **Awkward to read while writing.** The dashboard and the logger both touching
  the same file at once can cause errors, especially on Windows.
- **No built-in structure.** Nothing stops a typo in a column or a missing value
  from creeping in; every program that reads the file has to check for itself.

## Option 2: SQLite

### What it is
SQLite is a complete database that lives in **one ordinary file** on the laptop
(for example `envnet.db`). There is no separate program to install or keep
running: Python talks to it through the `sqlite3` module that comes with every
Python installation. Data is kept in *tables* (like spreadsheet sheets with fixed
columns) and questions are asked in SQL, the standard language for databases.

**Everyday comparison:** a filing cabinet with labelled drawers and an index. It
is still just one piece of furniture in your room, but you can go straight to
"node 2, last hour" without leafing through everything.

### How it would look in this project
The logger creates two tables, matching the message types in
[docs/protocol.md](../docs/protocol.md): `telemetry` (one row per 10-second
reading) and `events` (motion changes and online/offline status). An *index* on
node and time keeps lookups fast. The dashboard asks questions such as:

```sql
SELECT time, temp_c FROM telemetry
WHERE node = 'node2' AND time > datetime('now', '-1 hour');
```

Turning on SQLite's *WAL mode* (one setting) lets the dashboard read while the
logger is writing.

### Pros
- **Nothing to install.** Built into Python, on Windows as on any other system.
- **One file.** Back it up, copy it, or email it like any document. Free tools
  such as DB Browser for SQLite open it to look around.
- **Fast questions.** Filtering by node and time, averages per hour, comparing
  rooms: all one line of SQL, and quick at this size even after a year.
- **Safe against crashes.** SQLite uses *transactions*, so a reading is either
  fully saved or not saved at all, even if the power goes.
- **Works with everything in Python:** pandas can load a query straight into a
  table for analysis, and the dashboard frameworks being considered (Streamlit,
  Dash, FastAPI) all work with it.
- **The most widely used database in the world,** with excellent documentation.

### Cons
- **One writer at a time.** Only one program should write to the file at once.
  Here that is just the logger, so it is not a problem, but it would be if many
  separate programs needed to write.
- **Lives on one computer.** Another computer cannot connect to it over the
  network; it would have to go through the dashboard or a copy of the file.
- **No built-in time-series helpers.** Things like "average per 5 minutes" or
  "delete readings older than 90 days" are written by hand in SQL (a few lines
  each), where a time-series database does them for you.
- **Keep it out of synced folders.** A cloud-sync tool (OneDrive, Dropbox)
  copying the file while it is being written can lock or damage it. Store the
  database in a folder that is not synced and back it up separately.

## Option 3: InfluxDB

### What it is
InfluxDB is a *time-series database*: a database built specifically for
measurements stamped with a time, such as sensor readings or server statistics.
It runs as a separate program (a *server*) on the laptop, and has its own web
page for browsing data. Data is sent to it with a Python library or directly from
tools such as *Telegraf*, which can read MQTT messages and store them without any
code.

**Everyday comparison:** a records office built just for measurements. It files
everything by time automatically, can tell you hourly averages instantly, and
throws away old records on a schedule. But it is a separate office that has to
be set up and kept open.

### How it would look in this project
InfluxDB runs on the laptop next to Mosquitto. Either the Python logger writes to
it, or Telegraf subscribes to `envnet/+/telemetry` and stores readings with no
code at all. Charts can come from InfluxDB's own web page, from *Grafana*, or
from the Python dashboard.

### Pros
- **Made for exactly this kind of data.** Averages over time windows, downsampling
  (keeping only hourly averages for old data) and automatic deletion of old data
  (*retention*) are built in.
- **Can skip writing a logger** by using Telegraf's MQTT input.
- **Pairs well with Grafana,** a popular free tool for professional-looking live
  charts, if a ready-made dashboard is ever preferred to a Python one.
- **Handles far more data** than this project will ever produce.

### Cons
- **Another program to install and keep running** on the laptop, alongside
  Mosquitto. If it is not running, readings are lost (unless the logger buffers).
- **More to learn.** Its concepts (buckets, measurements, tags, fields) and query
  language are specific to InfluxDB.
- **Versions differ a lot.** Versions 1, 2 and 3 use different query languages
  (InfluxQL, Flux, SQL) and tools, so tutorials often do not match the version
  installed. Version 2's Flux language is now in maintenance mode, with no new features.
- **Overkill at this size.** Its strengths show with millions of readings a day,
  not tens of thousands.

## Option 4: PostgreSQL with TimescaleDB

### What it is
*PostgreSQL* is a powerful, free, general-purpose database server used by many
companies. *TimescaleDB* is an add-on that gives it time-series features similar
to InfluxDB's, while keeping normal SQL.

**Everyday comparison:** a full professional archive with a specialist
measurements department. It can do anything, and it speaks the same language
(SQL) as SQLite, but it is a whole building to run.

### How it would look in this project
PostgreSQL (with TimescaleDB added) runs as a service on the laptop. The Python
logger writes to it with the `psycopg` library, and the dashboard (or Grafana)
reads from it.

### Pros
- **Standard SQL** plus time-series helpers such as `time_bucket()` for "average
  per 5 minutes", automatic compression, and retention policies.
- **Many programs at once.** Several writers and readers, including other
  computers on the network, can use it at the same time.
- **Room to grow.** If the project became a large deployment, this would scale
  with it, and SQL learned with SQLite carries over.

### Cons
- **Heaviest setup.** Installing PostgreSQL and then TimescaleDB on Windows takes
  several steps (or Docker), plus user accounts and passwords.
- **Always-on server** using memory and starting with the laptop.
- **Much more than needed** for three nodes on one laptop.

## Option 5: MongoDB

### What it is
MongoDB is a *document database*: instead of tables with fixed columns, it stores
each record as a JSON-like document. Since version 5.0 it has *time series
collections*, a storage mode tuned for readings over time.

**Everyday comparison:** a cabinet of folders where each folder can hold a
differently shaped form. Flexible, but you lose the neat, uniform columns that
make comparisons easy.

### How it would look in this project
MongoDB runs as a server on the laptop. The logger could store each MQTT JSON
message almost unchanged using the `pymongo` library.

### Pros
- **Matches the message format.** The nodes already send JSON, so messages can be
  stored nearly as they arrive.
- **Flexible.** If a node adds a new sensor field, nothing needs changing first.

### Cons
- **Another server to install and run,** like InfluxDB and PostgreSQL.
- **Its own query language,** not SQL, so skills transfer less to other tools.
- **Flexibility is not needed here.** The readings have a fixed, known shape
  (see [docs/protocol.md](../docs/protocol.md)), which is exactly what tables
  handle best.
- **Weaker fit for analysis.** Averages and comparisons over time are less direct
  than in SQL or a time-series database.

## Other options briefly considered

- **Live only, no storage.** The dashboard shows the latest values and forgets
  them. Zero work, but no charts of history and nothing to analyse later.
- **DuckDB.** A single-file database like SQLite, but tuned for analysing large
  tables rather than for adding one row at a time. A good tool for analysing
  exported data later (it can read SQLite and CSV files directly), but not the
  best choice for a live logger.

## Options compared

| | CSV files | SQLite | InfluxDB | PostgreSQL + TimescaleDB | MongoDB |
|---|---|---|---|---|---|
| Install on the laptop | Nothing | Nothing (built into Python) | Server program | Server + add-on | Server program |
| Must be kept running | No | No | Yes | Yes | Yes |
| Stored as | Text files | One file | Server's own folder | Server's own folder | Server's own folder |
| Asking questions | Read whole file (pandas) | SQL | InfluxQL / Flux / SQL (by version) | SQL + time helpers | MongoDB queries |
| Time-series helpers (averages per window, auto-delete old data) | None | Write by hand | Built in | Built in | Some built in |
| Safe if power is lost mid-write | No | Yes | Yes | Yes | Yes |
| Read while writing (logger + dashboard) | Risky | Yes (WAL mode) | Yes | Yes | Yes |
| Several computers can connect | Via shared files | No | Yes | Yes | Yes |
| Open in Excel / share easily | Yes | Export or tools | Export | Export | Export |
| Grafana support | Plugin | Plugin | Built in | Built in | Plugin |
| Setup effort | Very low | Low | Medium | High | Medium |
| Fit for this project | OK for a first test | **Best** | Good if it grows | Overkill | Poor fit |

## Recommendation

**SQLite**, which matches the current preference. For three nodes and one laptop
it gives almost everything the larger databases offer, with none of their setup:
nothing to install, nothing to keep running, crash-safe writes, fast questions in
standard SQL, and a single file that is easy to back up or share. Its main limit,
one writer at a time, does not matter here because only the logger writes.

Practical notes if SQLite is chosen:
- Store the file outside any OneDrive-synced folder, or at least outside the
  repository folder (`*.db` and `*.sqlite` are already gitignored).
- Turn on WAL mode so the dashboard can read while the logger writes.
- Use two tables, `telemetry` and `events`, with an index on node and time.
- Store the laptop's arrival time in *UTC* and convert to local time only for
  display, to avoid confusion when the clocks change.
- Add a CSV export button or script for sharing data with spreadsheet users.

**When to choose something else:**
- **CSV** for a quick first test before the logger is properly written.
- **InfluxDB** if a no-code setup with Telegraf and Grafana is preferred to a
  Python dashboard, or the network grows to dozens of nodes.
- **PostgreSQL + TimescaleDB** if several computers must write to or read from
  the data at once, or the project moves to a server.
- **MongoDB** only if message formats become unpredictable, which the current
  protocol avoids.

Moving later is not hard: the logger is the only part that writes, so switching
database means changing one small program and copying the old data across.

## Glossary

| Term | Meaning |
|---|---|
| **Broker (MQTT broker)** | The program in the middle that receives every MQTT message and hands it to whoever asked for it. Here it is Mosquitto, running on the laptop. |
| **CSV** | Comma-Separated Values: a plain text file with one record per line and values separated by commas. Opens in any spreadsheet. |
| **Database** | Software (or a file) that stores data in an organised way so it can be added to and searched quickly. |
| **Document database** | A database that stores each record as a self-contained JSON-like "document" instead of a row in a fixed table. MongoDB is one. |
| **Docker** | A tool that runs pre-packaged programs in isolated boxes, often used to install servers without a long setup. |
| **Downsampling** | Replacing many detailed readings with fewer summary ones (for example, hourly averages) to save space for old data. |
| **DuckDB** | A single-file database designed for analysing large tables quickly. |
| **Grafana** | A free tool for building live charts and dashboards from databases. |
| **Index** | An extra lookup structure in a database, like the index at the back of a book, that makes finding rows by certain columns fast. |
| **InfluxDB** | A time-series database server. |
| **JSON** | A text format for structured data, like `{"temp_c": 22.4}`. The nodes send their readings in it. |
| **Logger** | In this note, the small Python program that receives each MQTT message and saves it in the database. |
| **MongoDB** | A popular document database server. |
| **MQTT** | The messaging method the nodes use to send readings to the laptop. See [transport-options.md](transport-options.md). |
| **pandas** | A popular Python library for working with tables of data, like a programmable spreadsheet. |
| **PostgreSQL** | A powerful, free, general-purpose database server. |
| **Query** | A question asked of a database, such as "all temperatures from node 2 in the last hour". |
| **Retention** | A rule for how long data is kept before it is deleted automatically. |
| **Sensor node** | One of the ESP32 boards with its sensors, placed in one room. |
| **Server** | A program that runs in the background and answers requests from other programs. InfluxDB, PostgreSQL and MongoDB are servers; SQLite is not. |
| **SQL** | Structured Query Language: the standard language for asking questions of table-based databases. Used by SQLite, PostgreSQL and others. |
| **SQLite** | A complete database stored in a single file, built into Python. |
| **Table** | Data arranged in rows and fixed columns, like a spreadsheet sheet. |
| **Telegraf** | A free data-collection tool from the makers of InfluxDB that can read MQTT messages and store them without custom code. |
| **Time-series database** | A database specialised for measurements stamped with a time. |
| **TimescaleDB** | An add-on that gives PostgreSQL time-series features. |
| **Transaction** | A group of database changes that is saved completely or not at all, so a crash cannot leave half-saved data. |
| **UTC** | Coordinated Universal Time: a single world time with no daylight saving changes, used to store timestamps unambiguously. |
| **WAL mode** | Write-Ahead Logging: a SQLite setting that lets programs read the database while another program is writing to it. |

## Sources
- [SQLite: About SQLite](https://www.sqlite.org/about.html) and [Appropriate Uses For SQLite](https://www.sqlite.org/whentouse.html): single-file design, where it fits and where it does not
- [SQLite: Write-Ahead Logging](https://www.sqlite.org/wal.html): reading while writing, one writer at a time
- [SQLite: Atomic Commit](https://www.sqlite.org/atomiccommit.html): crash safety
- [Python `sqlite3` module documentation](https://docs.python.org/3/library/sqlite3.html): built into Python
- [Python `csv` module documentation](https://docs.python.org/3/library/csv.html)
- [InfluxDB documentation (InfluxData)](https://docs.influxdata.com/): versions 1, 2 and 3, query languages, retention
- [Telegraf MQTT Consumer input plugin](https://github.com/influxdata/telegraf/tree/master/plugins/inputs/mqtt_consumer): storing MQTT messages without code
- [TimescaleDB documentation](https://docs.timescale.com/): `time_bucket()`, compression, retention, Windows install
- [PostgreSQL](https://www.postgresql.org/)
- [MongoDB time series collections](https://www.mongodb.com/docs/manual/core/timeseries-collections/): available since MongoDB 5.0
- [DuckDB](https://duckdb.org/): analysis-focused single-file database
- [Grafana data sources](https://grafana.com/docs/grafana/latest/datasources/): built-in InfluxDB and PostgreSQL support
- Size per day measured by writing 25,920 sample telemetry rows (one day for three nodes) to SQLite with a node and time index, and to CSV
