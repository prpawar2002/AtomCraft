#include <WiFi.h>

const char* ssid = "uniwide";
const char* password = "ENTER_PASSWORD";

WiFiServer server(80);

void setup() {
  Serial.begin(9600);        // Debug
  Serial2.begin(9600, SERIAL_8N1, 16, 17);  // RX=16, TX=17
  
  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("WiFi connected");
  server.begin();
}

void loop() {
  WiFiClient client = server.available();
  if (client) {
    while (client.connected()) {
      if (Serial2.available()) {
        String data = Serial2.readStringUntil('\n');
        client.print("From Teensy: ");
        client.println(data);
      }
    }
    client.stop();
  }
}
