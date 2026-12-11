"""Pretend to be the sensor nodes, for testing without hardware.

Publishes the same topics and payloads as firmware/sensor_node (see
docs/protocol.md): a retained "online" status, telemetry every 10 s, and a
motion message whenever the simulated PIR changes. Values drift slowly, a
reading is occasionally dropped to test lost-message detection, and stopping
the script makes the broker publish "offline" through each node's last will,
then clears the retained status, so simulated nodes do not reappear when the
real system starts later.

Usage:
    python fake_nodes.py                         # node1..node3, every 10 s
    python fake_nodes.py --nodes 2 --interval 2  # faster, for quick tests
"""

import argparse
import json
import math
import random
import signal
import sys
import time

import paho.mqtt.client as mqtt


class FakeNode:
    def __init__(self, node_id: str, host: str, port: int, rng: random.Random):
        self.node_id = node_id
        self.rng = rng
        self.seq = 0
        self.start = time.monotonic()
        self.pir = False
        self.motion_since_last = False
        self.base_temp = rng.uniform(19, 24)
        self.base_rh = rng.uniform(40, 55)

        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"fake-{node_id}")
        self.client.will_set(self.topic("status"), "offline", qos=1, retain=True)
        self.client.connect(host, port, keepalive=15)
        self.client.loop_start()
        self.client.publish(self.topic("status"), "online", qos=1, retain=True)

    def topic(self, kind: str) -> str:
        return f"envnet/{self.node_id}/{kind}"

    def uptime_ms(self) -> int:
        return int((time.monotonic() - self.start) * 1000)

    def next_seq(self) -> int:
        seq = self.seq
        self.seq += 1
        return seq

    def step_pir(self) -> None:
        """Called once a second: occasionally start or stop motion."""
        if self.rng.random() < (0.15 if self.pir else 0.02):
            self.pir = not self.pir
            self.motion_since_last |= self.pir
            body = {"node": self.node_id, "seq": self.next_seq(),
                    "uptime_ms": self.uptime_ms(), "motion": self.pir}
            self.client.publish(self.topic("motion"), json.dumps(body))

    def send_telemetry(self) -> None:
        seq = self.next_seq()
        if self.rng.random() < 0.02:
            return  # simulate a lost message: seq skips one
        t = time.time()
        day = math.sin(2 * math.pi * (t % 86400) / 86400)
        body = {
            "node": self.node_id,
            "seq": seq,
            "uptime_ms": self.uptime_ms(),
            "temp_c": round(self.base_temp + 2 * day + self.rng.gauss(0, 0.1), 2),
            "rh_pct": round(self.base_rh - 5 * day + self.rng.gauss(0, 0.5), 1),
            "pressure_hpa": round(1013 + 3 * math.sin(t / 20000) + self.rng.gauss(0, 0.1), 1),
            "light_mv": max(0, int(1500 + 1200 * day + self.rng.gauss(0, 40))),
            "motion": self.motion_since_last or self.pir,
            "rssi_dbm": int(self.rng.gauss(-62, 4)),
        }
        self.motion_since_last = False
        self.client.publish(self.topic("telemetry"), json.dumps(body))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--host", default="localhost")
    parser.add_argument("--port", type=int, default=1883)
    parser.add_argument("--nodes", type=int, default=3)
    parser.add_argument("--interval", type=float, default=10, help="seconds between telemetry")
    parser.add_argument("--seed", type=int, help="random seed, for repeatable runs")
    args = parser.parse_args()

    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))  # stop cleanly when killed too
    rng = random.Random(args.seed)
    nodes = [FakeNode(f"node{i}", args.host, args.port, rng) for i in range(1, args.nodes + 1)]
    print(f"Publishing as {', '.join(n.node_id for n in nodes)} to {args.host}:{args.port}. Ctrl+C to stop.")

    next_telemetry = time.monotonic()
    try:
        while True:
            for node in nodes:
                node.step_pir()
            if time.monotonic() >= next_telemetry:
                for node in nodes:
                    node.send_telemetry()
                next_telemetry += args.interval
            time.sleep(min(1.0, args.interval))
    except KeyboardInterrupt:
        pass
    finally:
        # Drop the connections without a clean disconnect, as a node losing
        # power would, so the broker publishes each last will ("offline").
        for node in nodes:
            node.client.loop_stop()
            node.client.socket().close()
        time.sleep(1)  # let the broker publish each last will
        cleaner = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="fake-cleanup")
        cleaner.connect(args.host, args.port)
        cleaner.loop_start()
        for node in nodes:
            # An empty retained message deletes the broker's retained status.
            cleaner.publish(node.topic("status"), b"", qos=1, retain=True).wait_for_publish(2)
        cleaner.loop_stop()
        cleaner.disconnect()


if __name__ == "__main__":
    main()
