"""Print every message the sensor nodes publish, with the laptop's time.

A quick check that the broker and nodes work before the dashboard exists.

Usage:
    pip install -r requirements.txt
    python mqtt_listen.py                # broker on this laptop
    python mqtt_listen.py 192.168.1.50   # broker elsewhere
"""

import json
import sys
from datetime import datetime

import paho.mqtt.client as mqtt

TOPIC = "envnet/#"


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code.is_failure:
        print(f"Connect failed: {reason_code}")
        return
    print(f"Connected, subscribing to {TOPIC}")
    client.subscribe(TOPIC)


def on_message(client, userdata, msg):
    stamp = datetime.now().isoformat(timespec="seconds")
    text = msg.payload.decode("utf-8", errors="replace")
    try:
        body = json.dumps(json.loads(text))
    except json.JSONDecodeError:
        body = text  # status messages are plain text: online / offline
    retained = " (retained)" if msg.retain else ""
    print(f"{stamp}  {msg.topic}{retained}  {body}")


def main():
    host = sys.argv[1] if len(sys.argv) > 1 else "localhost"
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="envnet-listener")
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(host, 1883, keepalive=60)
    try:
        client.loop_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
