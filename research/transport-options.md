# Transport options: how the sensor nodes send their readings

**Question:** What is the best way for three small ESP32 sensor boards to send their readings to a laptop that shows them on a dashboard?
**Date:** 2026-11-29
**Author:** Claude, for Julian

Written so that someone without a technical background can follow it. Words in
*italics* the first time they appear are explained in the [Glossary](#glossary)
at the end.

## Summary

There are three common ways for the boards to send data: **ESP-NOW**, **Wi-Fi + MQTT**,
and **Wi-Fi + HTTP**. ESP-NOW lets the boards talk to each other directly by radio,
without a home Wi-Fi network, but the laptop cannot hear it without an extra board.
MQTT uses the normal Wi-Fi network and a small "post office" program on the laptop
that passes messages on. HTTP uses Wi-Fi the same way a web browser does. For this
project, **Wi-Fi + MQTT** was chosen (2026-11-29): it is simple to set up, it suits
readings that arrive every few seconds, and the laptop can receive the messages directly.

## Background: what problem are we solving?

The project has three *sensor nodes*. Each node is a small circuit board (an
*ESP32*) with sensors that measure temperature, humidity, air pressure, light and
movement in one room. Every few seconds each node has a new set of readings. Those
readings have to travel to a laptop, which stores them and draws them on a
*dashboard* (a screen of live charts and numbers).

The method the readings use to travel is called the *transport*. Choosing it is a
bit like choosing how three people in different rooms report to a manager: they
could use walkie-talkies, drop notes in a shared post office, or ring the manager
on the phone. Each works, with different trade-offs.

## Option 1: ESP-NOW

### What it is
ESP-NOW is a radio method made by Espressif, the company that makes the ESP32.
The boards send short messages straight to each other through the air, using
the same radio hardware as Wi-Fi but **without needing a Wi-Fi router**.

**Everyday comparison:** walkie-talkies. Each board can call another board
directly. There is no network in between, so nothing needs to be set up, but only
devices with the same kind of walkie-talkie can listen in.

### How it would look in this project
A laptop has no ESP-NOW radio, so a fourth ESP32 would act as a *gateway*: it
listens for the nodes over ESP-NOW and passes everything to the laptop over a USB
cable.

```
 Room 1          Room 2          Room 3
[Node 1]        [Node 2]        [Node 3]
    \               |               /
     \--------- ESP-NOW radio -----/
                    |
             [Gateway ESP32]
                    |  USB cable
                [ Laptop ] ──> dashboard
```

### Pros
- **No Wi-Fi network needed.** Works anywhere: outdoors, in a garage, at a venue
  with locked-down Wi-Fi.
- **Fast and light.** Messages arrive in a few thousandths of a second, and a
  board can wake up, send, and go back to sleep very quickly, which matters if the
  nodes ever run on batteries.
- **Good range** between boards, often further than a home router reaches,
  especially with a clear line of sight.

### Cons
- **The laptop cannot listen directly.** An extra ESP32 gateway and its own
  program are needed, which is one more thing to build and one more thing that
  can fail.
- **Small messages.** Each message is limited to about 250 characters of data, so
  the data must be packed carefully.
- **No built-in delivery to the laptop.** The gateway has to be written to
  forward messages, check them, and cope with errors. MQTT and HTTP get much of
  this from existing software.
- **Espressif only.** Only ESP boards can take part.
- **Clashes with Wi-Fi.** If a board also joins a Wi-Fi network, both must use the
  same radio *channel*, which adds setup.

## Option 2: Wi-Fi + MQTT (chosen)

### What it is
Every board joins the normal Wi-Fi network, like a phone does. A small program
called a *broker* runs on the laptop (this project uses one called *Mosquitto*).
Nodes *publish* their readings to the broker under a label called a *topic*, for
example `envnet/node1/telemetry`. Any program that wants those readings, such as
the dashboard, *subscribes* to the topic, and the broker passes each message on
as it arrives.

**Everyday comparison:** a post office with labelled pigeonholes. Each node drops
a note into its pigeonhole. The dashboard has asked for a copy of everything put
in those pigeonholes, so the post office hands it each note as soon as it lands.
The nodes do not need to know who is reading; the dashboard does not need to know
how many nodes there are.

### How it would look in this project

```
 Room 1          Room 2          Room 3
[Node 1]        [Node 2]        [Node 3]
    \               |               /
     \------ home Wi-Fi router ----/
                    |
   Laptop:  [ Mosquitto broker ]
                    |  passes messages on
            [ Python dashboard ]
```

### Pros
- **No extra hardware.** The laptop receives the readings directly over Wi-Fi.
- **Made for sensor data.** MQTT was designed for many small devices sending
  frequent small messages, so it is light on the boards and the network.
- **Loose connections.** Nodes and dashboard only talk to the broker, so either
  side can be restarted, or more nodes or more screens added, without changing
  the others.
- **Knows when a node drops off.** Each node leaves a *last will* message with the
  broker. If the node loses power, the broker announces it as `offline`, so the
  dashboard can show it.
- **Well supported.** Free, widely used software exists for the boards
  (PubSubClient), the broker (Mosquitto) and Python (paho-mqtt).

### Cons
- **Needs a Wi-Fi network** that all devices can join. Many university or
  workplace networks block devices like these.
- **The broker must be running.** If the laptop is off or Mosquitto is not
  started, readings are lost.
- **The laptop needs a fixed address** on the network so the nodes can find it,
  and its firewall must let the messages in. This is a one-off setup step.
- **Wi-Fi uses more power** than ESP-NOW, which only matters if the nodes later
  run on batteries.

## Option 3: Wi-Fi + HTTP

### What it is
HTTP is the method web browsers use to load web pages. Each board joins Wi-Fi
and, every few seconds, sends its readings to a small *web server* program on
the laptop, the same way a website form sends what you typed. The server replies
"got it", and the dashboard reads what the server has stored.

**Everyday comparison:** phoning the manager. Each node rings the laptop, reads
out its numbers, hears "thanks", and hangs up. It is a familiar and reliable way
to report, but every report is a separate phone call.

### How it would look in this project

```
 Room 1          Room 2          Room 3
[Node 1]        [Node 2]        [Node 3]
    \               |               /
     \------ home Wi-Fi router ----/
                    |
   Laptop:  [ Python web server ]
                    |
            [ Python dashboard ]
```

### Pros
- **Very familiar.** HTTP is the most widely known way to send data, with many
  tutorials, and it is easy to test with a web browser or common tools.
- **Confirmation for every reading.** The server answers each message, so the
  node knows whether it arrived.
- **No extra programs to install** beyond Python, since the web server can be part
  of the dashboard program.

### Cons
- **Heavier per message.** Each reading needs a new connection and extra header
  text, so it is slower and uses more power and data than MQTT.
- **One direction at a time.** The laptop cannot easily send a message to a node
  on its own initiative; the node has to ask.
- **Fast events are awkward.** Movement alerts either wait for the next report or
  need an extra request, and the dashboard has to keep asking the server for new
  data (*polling*) unless more machinery is added.
- **Has to detect offline nodes itself,** by noticing that reports have stopped.
- Still needs a Wi-Fi network and a fixed laptop address, like MQTT.

## Options compared

| | ESP-NOW | Wi-Fi + MQTT | Wi-Fi + HTTP |
|---|---|---|---|
| Needs a Wi-Fi router | No | Yes | Yes |
| Extra hardware | Gateway ESP32 + USB cable | None | None |
| Software on the laptop | Program to read the gateway over USB | Mosquitto broker + Python | Python web server |
| Suits frequent small readings | Yes | Yes, designed for it | Works, but heavier |
| Instant movement alerts | Yes | Yes | Awkward |
| Knows when a node goes offline | Must be built | Built in (last will) | Must be built |
| Power use (for batteries later) | Lowest | Medium | Highest |
| Setup effort | Medium (gateway firmware) | Low to medium (broker, firewall) | Low |
| Works only with ESP boards | Yes | No | No |

## Recommendation

**Wi-Fi + MQTT**, which is what the project now uses (see
[docs/decisions.md](../docs/decisions.md), decision 5). The laptop is already the
coordinator and all devices can share a home Wi-Fi network, so MQTT needs no
extra hardware. It is built for exactly this kind of steady stream of small
readings, sends movement alerts instantly, and tells the dashboard when a node
drops off.

ESP-NOW would be the better choice if the network had to work **without Wi-Fi**
(for example outdoors) or if the nodes moved to **battery power** and had to save
every bit of energy. HTTP is a reasonable fallback if installing a broker on the
laptop is not possible.

The detailed message format is in [docs/protocol.md](../docs/protocol.md).

## Glossary

| Term | Meaning |
|---|---|
| **Broker** | In MQTT, the program in the middle that receives every message and hands it to whoever asked for it. Like a post office. Here it runs on the laptop. |
| **Channel** | One of several radio frequency "lanes" that Wi-Fi can use. Two devices must be on the same lane to hear each other. |
| **Coordinator** | The device that collects readings from all the nodes. In this project, the laptop. |
| **Dashboard** | A screen showing live charts and numbers, here the readings from each room. |
| **ESP32** | A small, cheap circuit board with a processor and built-in Wi-Fi and Bluetooth radios, made by Espressif. It is the "brain" of each sensor node. |
| **ESP-NOW** | Espressif's own method for ESP boards to send short radio messages directly to each other without a Wi-Fi router. |
| **Firewall** | Security software on a computer that blocks unexpected incoming connections. It has to be told to let the nodes' messages through. |
| **Firmware** | The program that runs on a small device such as the ESP32. |
| **Fixed (static) IP address** | A network address that does not change. An *IP address* is a device's number on the network, like a house number on a street; the nodes need the laptop's to stay the same so they can always find it. |
| **Gateway** | A device that connects two different kinds of network and passes messages between them, here from ESP-NOW radio to the laptop's USB port. |
| **HTTP** | HyperText Transfer Protocol: the set of rules web browsers and websites use to send pages and form data to each other. |
| **Last will** | In MQTT, a message a node leaves with the broker when it connects ("say I'm offline if I disappear"). The broker sends it if the node stops responding. |
| **Mosquitto** | A free, widely used MQTT broker program. |
| **MQTT** | Message Queuing Telemetry Transport: a set of rules for small devices to send short messages through a broker. Designed for sensors. |
| **Node (sensor node)** | One of the sensor boards, an ESP32 with its sensors, placed in one room. |
| **paho-mqtt** | A free Python library (ready-made code) that lets a Python program talk to an MQTT broker. Used by the dashboard. |
| **Polling** | Repeatedly asking "anything new?" instead of being told when something changes. |
| **Protocol** | An agreed set of rules for how devices format and exchange messages, like a shared language and etiquette. |
| **PubSubClient** | A free library for the ESP32 (and other Arduino boards) that lets it send and receive MQTT messages. |
| **Publish / subscribe** | In MQTT, *publishing* means sending a message under a topic; *subscribing* means asking the broker for every message under a topic. |
| **Router** | The box that runs a home Wi-Fi network and connects devices to each other and to the internet. |
| **Topic** | In MQTT, the label a message is filed under, written like a folder path, for example `envnet/node1/telemetry`. |
| **Transport** | The method used to move data from the nodes to the laptop. The subject of this note. |
| **USB** | The common cable and plug used to connect devices to a computer, here also used to power the boards. |
| **Web server** | A program that waits for HTTP requests (from browsers or devices) and answers them. |
| **Wi-Fi** | The standard wireless network found in homes and offices. |

## Sources
- [ESP-NOW, ESP-IDF Programming Guide (Espressif)](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/network/esp_now.html): message size limit, channel requirement, peer limits
- [MQTT: The Standard for IoT Messaging (mqtt.org)](https://mqtt.org/): what MQTT is and what it is designed for
- [Eclipse Mosquitto](https://mosquitto.org/): the broker used in this project
- [PubSubClient (Nick O'Leary)](https://github.com/knolleary/pubsubclient): MQTT library for the ESP32
- [Eclipse Paho Python client](https://github.com/eclipse-paho/paho.mqtt.python): MQTT library for Python
- [An overview of HTTP (MDN Web Docs)](https://developer.mozilla.org/en-US/docs/Web/HTTP/Overview): how HTTP requests and responses work
