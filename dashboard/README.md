# dashboard

Python dashboard that shows live readings for each node (room).

_Placeholder: not written yet. The framework is still open (Streamlit, Dash, or
FastAPI + web page), see [docs/open-questions.md](../docs/open-questions.md)._

Planned behaviour:
- Subscribe to the Mosquitto broker on the laptop with `paho-mqtt` (`envnet/#`).
- Show the latest telemetry per node, motion events, and which nodes are online
  (from the retained `status` topic).
- Map node IDs (`node1` to `node3`) to room names here, not in the firmware.

Topics and payloads: [docs/protocol.md](../docs/protocol.md).
