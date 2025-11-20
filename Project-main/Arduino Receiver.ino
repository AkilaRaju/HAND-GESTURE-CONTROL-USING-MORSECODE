//Arduino Code Receiver:
#include <SPI.h>
#include <LoRa.h>
// RGB LED pins
const int redPin = 5;
const int greenPin = 6;
const int bluePin = 7;
void setup() {
  Serial.begin(9600);
  while (!Serial);
  pinMode(redPin, OUTPUT);
  pinMode(greenPin, OUTPUT);
  pinMode(bluePin, OUTPUT);
  clearLEDs();
  if (!LoRa.begin(433E6)) {
    Serial.println("LoRa init failed. Check wiring.");
    while (true);
  }
  Serial.println("LoRa Receiver Ready");
}
void loop() {
  int packetSize = LoRa.parsePacket();
  if (packetSize) {
    int code = LoRa.read();
    Serial.print("Received code via LoRa: ");
    Serial.println(code);
    Serial.print("RSSI: ");
    Serial.println(LoRa.packetRssi());
    showSignal(code);
  }
}
void showSignal(int code) {
  clearLEDs();
  switch (code) {
    case 1:
      digitalWrite(greenPin, HIGH);  // MEDICAL
      Serial.println("Signal: MEDICAL");
      break;
    case 2:
      digitalWrite(redPin, HIGH);    // EMERGENCY
      Serial.println("Signal: EMERGENCY");
      break;
    case 3:
      digitalWrite(bluePin, HIGH);   // HELP
      Serial.println("Signal: HELP");
      break;
    default:
      Serial.println("Unknown code received.");
      break;
  }
  delay(3000);
  clearLEDs();
}s
void clearLEDs() {
  digitalWrite(redPin, LOW);
  digitalWrite(greenPin, LOW);
  digitalWrite(bluePin, LOW);
}
