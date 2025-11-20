//Arduino Code Transmitter:
#include <SPI.h>
#include <LoRa.h>
void setup() {
  Serial.begin(9600);
  while (!Serial);

  if (!LoRa.begin(433E6)) {
    Serial.println("LoRa init failed. Check your wiring.");
    while (true);
  }
  Serial.println("LoRa Transmitter Ready");
}
void loop() {
  if (Serial.available()) {
    int code = Serial.read();
    Serial.print("Received from Python: ");
    Serial.println(code);
    LoRa.beginPacket();
    LoRa.write(code);
    LoRa.endPacket();
    Serial.print("Sent via LoRa: ");
    Serial.println(code);
  }
}
