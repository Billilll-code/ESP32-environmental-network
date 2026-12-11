# Changelog

This file tracks every change to the repository. It helps find where a bug
was introduced or where the code may have broken. It may be written by AI,
but every entry is reviewed by a person before it is committed.

Add a new entry at the **top** for each commit, using this format:

```markdown
## YYYY-MM-DD, contributor, commit title

### Overview
What was done in this commit.
- Files changed

### Bugs
Bugs reported, and whether and how they were fixed.

### Next steps
Suggested next steps.
```

---

## 2026-12-11, Julian, Record SQLite, topics and pins as decisions

### Overview
SQLite, the MQTT topics and the node pins are now settled decisions, and the
transport decision has its full reasons from the research note.
- `docs/decisions.md`: decision 5 reasons expanded; new decisions 7 (SQLite) and 8 (topics and pins)
- `docs/open-questions.md`: questions 1 and 7 removed
- `docs/architecture.md`, `docs/protocol.md`, `research/README.md`: point to the decisions

### Bugs
The node photo was a 3.5 MB JPEG named `.png`, with the phone's location in its
metadata. History was rewritten so the repository only ever holds a clean
1024 px PNG with no metadata.

### Next steps
- Build nodes 2 and 3
- Design a housing for the nodes (open question 8)

## 2026-12-11, Julian, Link the README images

### Overview
Turned on the image links in the README and listed the expected file names, so
pictures show up as soon as they are saved in `images/`.
- `README.md`: image links uncommented, placeholder notes removed
- `images/README.md`: new, file names and what each image shows

### Bugs
The images show as broken links until the files are added.

### Next steps
- Add the five images to `images/`

## 2026-12-11, Julian, Run on real hardware and tidy up the repository

### Overview
Changes from bringing up the first real node, plus a review of the whole
repository. The node runs on a 30-pin DOIT ESP32 DevKit V1 with a BMP280 (the
sensors turned out to be BMP280, not BME280: no humidity).
- `start.bat`, `start-demo.bat`, `stop.bat`: new; start and stop broker, ingest and dashboard with one double-click. Demo mode uses its own database
- `.gitattributes`: keep Windows line endings in `.bat` files
- `firmware/sensor_node/sensor_node.ino`: detects a BMP280 or BME280 and sends `rh_pct` as `null` for a BMP280; looks for a missing sensor again every 30 s
- `dashboard/app.py`: one card per node heard from in the last 15 minutes, three to a row; older nodes are listed with a toggle to show them; charts with no data (humidity on a BMP280) are left out
- `coordinator/ingest.py`: a retained status the broker replays is not stored again
- `coordinator/fake_nodes.py`: clears its retained status when it stops; stops cleanly on SIGTERM
- `coordinator/set_room.py`: `--remove` deletes a node and its readings
- `tests/test_ingest.py`: 2 new tests (16 in total)
- `docs/hardware.md`: board pinout; BMP280 notes, including CSB and SDO wiring
- `README.md`: status, system overview, wiring (BMP280, CSB, SDO), dashboard section, next steps (including a node housing), troubleshooting
- `docs/architecture.md`, `docs/open-questions.md`, `docs/protocol.md`, `firmware/README.md`, `coordinator/README.md`, `dashboard/README.md`, `hardware/schematics/README.md`: brought up to date

### Bugs
- Node could not connect (MQTT state -2): the Mosquitto Windows service was
  running in localhost-only mode and `start.bat` reused it. `start.bat` now
  stops with instructions when it finds that service.
- BMP280 not found: the firmware only looked for a BME280 (fixed), and the
  6-pin board needs CSB tied to 3V3 for I²C (documented).
- Simulated nodes stayed on the Live page after testing: fixed by the demo
  database, the retained-status cleanup and the 15-minute card rule.

### Next steps
- Build nodes 2 and 3
- Design a housing for the nodes (open question 8)
- Draw the schematic and add the README images
- Confirm SQLite, the pins and the topic layout as decisions (open questions 1 and 7)

## 2026-12-11, Julian, Add SQLite storage and Streamlit dashboard

### Overview
Readings are now stored and shown. An ingest service subscribes to `envnet/#`
and writes every message into SQLite (one table per MQTT topic, plus room
names). A Streamlit dashboard reads the database and has Live, History and
Health pages. A fake-node script publishes simulated readings so everything can
be tested before the hardware is soldered. Streamlit recorded as decision 6.
- `coordinator/schema.sql`, `envnet_db.py`, `ingest.py`, `set_room.py`, `fake_nodes.py`: new
- `dashboard/app.py`, `queries.py`, `requirements.txt`: new
- `tests/test_ingest.py`: new, 14 tests using recorded messages
- `.streamlit/config.toml`: new, turns off Streamlit's usage statistics
- `README.md`, `coordinator/README.md`, `dashboard/README.md`, `tests/README.md`: how to run it
- `docs/architecture.md`, `docs/protocol.md`, `docs/decisions.md`, `docs/open-questions.md`, `research/README.md`: updated

### Bugs
None known. Tested end to end with Mosquitto, the ingest service, three
simulated nodes and the dashboard; stopping the simulated nodes shows them as
offline through the broker's last-will message.

### Next steps
- Confirm SQLite as the storage decision (open question 1)
- Test with the real sensor nodes once the BME280 is soldered
- Run the ingest service automatically when the laptop starts

## 2026-11-30, Julian, Add dashboard framework research

### Overview
Compared five ways to build the dashboard (Streamlit, Dash, NiceGUI, Flask or
FastAPI with a hand-written page, Grafana) against what the Live, History and
Health pages need. Streamlit is recommended; the choice is still open.
- `research/dashboard-frameworks.md`: new
- `research/README.md`: added to the index
- `docs/open-questions.md`: question 2 links the research

### Bugs
None.

### Next steps
- Choose the dashboard framework and record it in `docs/decisions.md`
- Build the ingest service and SQLite schema on `add_database`

## 2026-11-29, Julian, Restyle README with setup, wiring and how it works

### Overview
Reorganised the README into the layout used in the project owner's other
projects: features, hardware components, wiring table, how it works, software
setup, usage and troubleshooting. Places for photos and diagrams are marked
"Image to be added", with commented-out image links under `images/`.
- `README.md`: rewritten

### Bugs
None.

### Next steps
- Add the photos and diagrams to `images/`
- Update the wiring table once the pins are confirmed

## 2026-11-29, Julian, Bring documentation up to date

### Overview
Audited every document against the current decisions (Wi-Fi + MQTT with
Mosquitto on the laptop, PubSubClient on the nodes, paho-mqtt on the laptop,
proposed topics and pins) and fixed stale or missing information. Storage is
described as SQLite-leaning but not decided.
- `README.md`: status line and system diagram (coordinator and proposed storage)
- `docs/architecture.md`: new Storage section; storage and dashboard details
- `docs/decisions.md`: reason for decision 5, taken from the transport research note
- `docs/open-questions.md`: storage and temperature sensor status
- `docs/hardware.md`: link to the proposed pin assignment
- `CONTRIBUTING.md`: Branches section linking the naming rule
- `coordinator/README.md`, `dashboard/README.md`, `firmware/README.md`, `hardware/schematics/README.md`, `data/README.md`: current state and plans
- `.gitignore`: SQLite journal, WAL and `.sqlite3` files

### Bugs
None.

### Next steps
- Add reasons for decisions 1, 2 and 4 in `docs/decisions.md`
- Confirm storage, MQTT topics and pins, then record them in `docs/decisions.md`

## 2026-11-29, Julian, Add branch naming rule

### Overview
Added a rule that branches are named by what they are used for, for example
`bug-fix_dashboard` or `add_database`.
- `docs/protocol.md`: new "Branch naming" section, separate from the MQTT spec

### Bugs
None.

### Next steps
None.

## 2026-11-29, Julian, Add database options research note

### Overview
Research note comparing CSV files, SQLite, InfluxDB, PostgreSQL + TimescaleDB
and MongoDB for storing node readings, written for a non-technical reader:
expected data volume, how each fits the MQTT architecture, pros and cons,
comparison table, recommendation (SQLite) and glossary.
- `research/database-options.md`: new
- `research/README.md`: index entry
- `docs/open-questions.md`: data storage status updated

### Bugs
None.

### Next steps
- Confirm the storage choice and record it in `docs/decisions.md`
- Write the MQTT-to-SQLite logger in `coordinator/`
- Summarise in the Drive research document

## 2026-11-29, Julian, Remove personal names from repository files

### Overview
Removed names from documentation. Names now appear only as the LICENSE
copyright holder, changelog contributors and research note authors.
- `CONTRIBUTING.md`: new rule on names; ownership line made neutral
- `docs/architecture.md`, `docs/decisions.md`, `docs/open-questions.md`, `docs/protocol.md`: names removed
- `CHANGELOG.md`, `research/transport-options.md`: contributor and author set to the person credited

### Bugs
None.

### Next steps
None.

## 2026-11-29, Julian, Add plain-language transport research note

### Overview
Research note comparing ESP-NOW, Wi-Fi + MQTT and Wi-Fi + HTTP, written for a
non-technical reader: what each does, pros and cons, architecture diagrams,
comparison table and glossary.
- `research/transport-options.md`: new
- `research/README.md`: index entry

### Bugs
None.

### Next steps
- Summarise in the Drive research document

## 2026-11-29, Julian, Add MQTT architecture and sensor node firmware

### Overview
Recorded the transport decision (Wi-Fi + MQTT, Mosquitto broker on the laptop)
and added a first MQTT sensor node sketch. Topic layout and pin choices are
proposals still to be confirmed.
- `docs/decisions.md`: decision 5, transport
- `docs/open-questions.md`: transport removed; topic layout and pins added as "proposed"
- `docs/architecture.md`: MQTT system diagram, transport, coordinator, proposed pins
- `docs/protocol.md`: new; topics, JSON payloads, timestamps
- `firmware/sensor_node/sensor_node.ino`: reads BME280, PIR and LDR, publishes over MQTT with a last-will status
- `firmware/sensor_node/secrets.h.example`: broker address, optional MQTT login, node ID
- `firmware/README.md`: library list and how to check a node
- `coordinator/mosquitto.conf`, `coordinator/mqtt_listen.py`, `coordinator/requirements.txt`: new; broker config and a test listener
- `coordinator/README.md`: Windows broker setup, firewall, fixed IP, troubleshooting
- `README.md`: system diagram and layout updated
- `.gitignore`: Mosquitto data and password files

### Bugs
None known. The sketch has not been compiled with the ESP32 core or run on
hardware yet. `mosquitto.conf` and `mqtt_listen.py` were tested against
Mosquitto 2.0.18 on Linux.

### Next steps
- Confirm the topic layout (`docs/protocol.md`) and pins (`docs/architecture.md`)
- Compile and flash one node; check it with `mqtt_listen.py`
- Set up a DHCP reservation for the laptop
- Choose the dashboard framework and storage

## 2026-11-28, Julian, Organise repository and add working rules

### Overview
Tidied the repository layout and added project working rules.
- `CHANGELOG.md`: moved from `docs/Changes.md` and given its first entries
- `CONTRIBUTING.md`: new; working rules for commits, changelog, research and decisions
- `docs/decisions.md`: new; decisions made so far
- `docs/open-questions.md`: decided items moved to `docs/decisions.md`
- `docs/architecture.md`: filled in what is decided
- `README.md`: hardware quantities for three full nodes, laptop coordinator, new layout
- `research/README.md`: research note rules and template
- `coordinator/README.md`, `dashboard/README.md`: updated for the laptop / Python decision
- `data/README.md`, `tests/README.md`: new, so the folders are tracked
- `src/`: removed (duplicated `firmware/`, `coordinator/` and `dashboard/`)

### Bugs
None.

### Next steps
- Research transport options (ESP-NOW, Wi-Fi + MQTT, HTTP) in `research/`
- Research data storage options
- Confirm sensor choices and buy enough for three nodes

## 2026-11-28, Julian, Add initial project scaffold

### Overview
Created the initial project structure.
- `README.md`, `LICENSE` (MIT), `.gitignore`
- `firmware/sensor_node/`: placeholder sketch and `secrets.h.example`
- `docs/`: hardware notes, architecture outline, open questions
- `coordinator/`, `dashboard/`, `hardware/schematics/`: placeholders

### Bugs
None.

### Next steps
Settle the open questions in `docs/open-questions.md`.
