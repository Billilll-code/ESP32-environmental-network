// Sensor node firmware (placeholder).
// Arduino IDE: the folder name must match this .ino file's name.
// Board: "ESP32 Dev Module" (esp32 core by Espressif).

#include "secrets.h"  // copy secrets.h.example to secrets.h; never commit it

void setup() {
  Serial.begin(115200);
  Serial.println("sensor_node: boot");
}

void loop() {
  delay(1000);
}
