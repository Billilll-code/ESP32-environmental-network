// Sensor node firmware: reads a BMP280 or BME280, an HC-SR501 PIR and an LDR divider,
// and publishes the readings to the Mosquitto broker on the laptop over MQTT.
// Topics and payloads: docs/protocol.md.
//
// Arduino IDE: the folder name must match this .ino file's name.
// Board: "ESP32 Dev Module" or "DOIT ESP32 DEVKIT V1" (esp32 core by Espressif).
// Wiring is for the 30-pin DOIT DevKit V1 layout, see docs/hardware.md.
// Libraries (Library Manager): PubSubClient (Nick O'Leary),
//   Adafruit BMP280 Library and Adafruit BME280 Library (both install
//   Adafruit Unified Sensor and BusIO too).

#include <WiFi.h>
#include <Wire.h>
#include <PubSubClient.h>
#include <Adafruit_BME280.h>
#include <Adafruit_BMP280.h>
#include <math.h>

#include "secrets.h"  // copy secrets.h.example to secrets.h; never commit it

// ---- Pins (proposed; see docs/architecture.md) ------------------------------
const int PIN_I2C_SDA = 21;
const int PIN_I2C_SCL = 22;
const int PIN_PIR     = 27;  // HC-SR501 OUT, ~3.3 V high
const int PIN_LDR     = 34;  // ADC1 channel, works while Wi-Fi is on

// ---- Timing -----------------------------------------------------------------
const unsigned long TELEMETRY_INTERVAL_MS = 10000;
const unsigned long WIFI_RETRY_MS         = 5000;
const unsigned long MQTT_RETRY_MS         = 5000;
const unsigned long BME_RETRY_MS          = 30000;  // look for a missing BMP/BME280 again

// ---- Topics -----------------------------------------------------------------
const char *TOPIC_ROOT = "envnet/" NODE_ID;
char topicStatus[48];
char topicTelemetry[48];
char topicMotion[48];

WiFiClient wifiClient;
PubSubClient mqtt(wifiClient);
Adafruit_BME280 bme;
Adafruit_BMP280 bmp(&Wire);

// Which pressure sensor answered. The two boards look alike and share pins and
// addresses; the BMP280 has no humidity sensor, so rh_pct is sent as null.
enum PressureSensor { SENSOR_NONE, SENSOR_BME280, SENSOR_BMP280 };
PressureSensor envSensor = SENSOR_NONE;
uint32_t seq = 0;
bool pirState = false;        // current PIR output
bool motionSinceLast = false; // latched until the next telemetry message
unsigned long lastTelemetry = 0;
unsigned long lastWifiAttempt = 0;
unsigned long lastMqttAttempt = 0;
unsigned long lastBmeAttempt = 0;

// ---- Sensors ----------------------------------------------------------------

PressureSensor beginEnvSensor() {
  // Breakouts use 0x76 or 0x77 depending on the SDO pin. Each library checks
  // the chip ID (BME280 0x60, BMP280 0x58), so only the right one succeeds.
  if (bme.begin(0x76, &Wire) || bme.begin(0x77, &Wire)) {
    Serial.println("BME280 found (temperature, humidity, pressure)");
    return SENSOR_BME280;
  }
  if (bmp.begin(0x76) || bmp.begin(0x77)) {
    Serial.println("BMP280 found (temperature, pressure; no humidity)");
    return SENSOR_BMP280;
  }
  Serial.println("No BME280 or BMP280 found (check wiring and solder joints)");
  return SENSOR_NONE;
}

// Appends ,"key":value to buf, or ,"key":null if the value is not a number.
void appendNumber(char *buf, size_t size, const char *key, float value, int decimals) {
  size_t len = strlen(buf);
  if (isnan(value)) {
    snprintf(buf + len, size - len, ",\"%s\":null", key);
  } else {
    snprintf(buf + len, size - len, ",\"%s\":%.*f", key, decimals, value);
  }
}

// ---- Network ----------------------------------------------------------------

void ensureWifi() {
  if (WiFi.status() == WL_CONNECTED) return;
  unsigned long now = millis();
  if (lastWifiAttempt != 0 && now - lastWifiAttempt < WIFI_RETRY_MS) return;
  lastWifiAttempt = now;
  Serial.printf("Connecting to Wi-Fi %s\n", WIFI_SSID);
  WiFi.disconnect();
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
}

void ensureMqtt() {
  if (WiFi.status() != WL_CONNECTED || mqtt.connected()) return;
  unsigned long now = millis();
  if (lastMqttAttempt != 0 && now - lastMqttAttempt < MQTT_RETRY_MS) return;
  lastMqttAttempt = now;

  Serial.printf("Connecting to MQTT %s:%d as %s\n", MQTT_HOST, MQTT_PORT, NODE_ID);
  const char *user = strlen(MQTT_USER) ? MQTT_USER : nullptr;
  const char *pass = strlen(MQTT_PASSWORD) ? MQTT_PASSWORD : nullptr;
  // Last will: the broker publishes "offline" (retained) if this node drops off.
  bool ok = mqtt.connect(NODE_ID, user, pass, topicStatus, 0, true, "offline");
  if (ok) {
    Serial.println("MQTT connected");
    mqtt.publish(topicStatus, "online", true);
  } else {
    Serial.printf("MQTT connect failed, state %d\n", mqtt.state());
  }
}

// ---- Publishing -------------------------------------------------------------

void publishMotion(bool motion) {
  char buf[128];
  snprintf(buf, sizeof(buf),
           "{\"node\":\"%s\",\"seq\":%lu,\"uptime_ms\":%lu,\"motion\":%s}",
           NODE_ID, (unsigned long)seq++, millis(), motion ? "true" : "false");
  if (mqtt.connected()) mqtt.publish(topicMotion, buf);
  Serial.printf("%s %s\n", topicMotion, buf);
}

void publishTelemetry() {
  float tempC = NAN, rhPct = NAN, pressureHpa = NAN;
  if (envSensor == SENSOR_BME280) {
    tempC = bme.readTemperature();
    rhPct = bme.readHumidity();
    pressureHpa = bme.readPressure() / 100.0f;
  } else if (envSensor == SENSOR_BMP280) {
    tempC = bmp.readTemperature();
    pressureHpa = bmp.readPressure() / 100.0f;
  }
  if (envSensor != SENSOR_NONE && isnan(tempC)) {
    Serial.println("Temperature/pressure sensor stopped answering");
    envSensor = SENSOR_NONE;  // look for it again
  }
  uint32_t lightMv = analogReadMilliVolts(PIN_LDR);

  char buf[320];
  snprintf(buf, sizeof(buf), "{\"node\":\"%s\",\"seq\":%lu,\"uptime_ms\":%lu",
           NODE_ID, (unsigned long)seq++, millis());
  appendNumber(buf, sizeof(buf), "temp_c", tempC, 2);
  appendNumber(buf, sizeof(buf), "rh_pct", rhPct, 1);
  appendNumber(buf, sizeof(buf), "pressure_hpa", pressureHpa, 1);
  size_t len = strlen(buf);
  snprintf(buf + len, sizeof(buf) - len,
           ",\"light_mv\":%lu,\"motion\":%s,\"rssi_dbm\":%d}",
           (unsigned long)lightMv, (motionSinceLast || pirState) ? "true" : "false",
           (int)WiFi.RSSI());

  if (mqtt.connected()) mqtt.publish(topicTelemetry, buf);
  Serial.printf("%s %s\n", topicTelemetry, buf);
  motionSinceLast = false;
}

// ---- Arduino entry points ---------------------------------------------------

void setup() {
  Serial.begin(115200);
  Serial.printf("\nsensor_node %s: boot\n", NODE_ID);

  snprintf(topicStatus, sizeof(topicStatus), "%s/status", TOPIC_ROOT);
  snprintf(topicTelemetry, sizeof(topicTelemetry), "%s/telemetry", TOPIC_ROOT);
  snprintf(topicMotion, sizeof(topicMotion), "%s/motion", TOPIC_ROOT);

  pinMode(PIN_PIR, INPUT);
  analogSetPinAttenuation(PIN_LDR, ADC_11db);  // full 0-3.3 V range
  Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL);
  envSensor = beginEnvSensor();

  WiFi.mode(WIFI_STA);
  mqtt.setServer(MQTT_HOST, MQTT_PORT);
  mqtt.setBufferSize(512);  // default 256 B is tight for the telemetry JSON
  ensureWifi();
}

void loop() {
  ensureWifi();
  ensureMqtt();
  mqtt.loop();

  // PIR: publish on every edge, and latch motion for the next telemetry message.
  // The HC-SR501 needs 30-60 s to settle after power-on, so expect noise at first.
  bool pir = digitalRead(PIN_PIR) == HIGH;
  if (pir != pirState) {
    pirState = pir;
    if (pir) motionSinceLast = true;
    publishMotion(pir);
  }

  unsigned long now = millis();

  // A sensor that was missing at boot (or came loose) is picked up again
  // without a reset.
  if (envSensor == SENSOR_NONE && now - lastBmeAttempt >= BME_RETRY_MS) {
    lastBmeAttempt = now;
    envSensor = beginEnvSensor();
  }

  if (now - lastTelemetry >= TELEMETRY_INTERVAL_MS) {
    lastTelemetry = now;
    publishTelemetry();
  }

  delay(20);
}
