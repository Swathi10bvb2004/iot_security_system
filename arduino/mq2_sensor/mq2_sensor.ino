#include <WiFi.h>

// ---------- WiFi Credentials ----------
const char* ssid = "YOUR_WIFI_SSID";          // your WiFi name
const char* password = "YOUR_WIFI_PASSWORD";   // your WiFi password

// ---------- Server ----------
WiFiServer server(8080);

// ---------- MQ-2 ----------
#define MQ2_PIN 34
int cleanAirValue = 0;
int threshold = 0;

// ---------- SETUP ----------
void setup() {
  Serial.begin(115200);

  // WiFi connect
  WiFi.begin(ssid, password);
  Serial.print("Connecting to WiFi");

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println("\n✅ WiFi connected");
  Serial.print("📡 IP Address: ");
  Serial.println(WiFi.localIP());

  server.begin();

  // MQ-2 warm-up
  Serial.println("🔥 Warming MQ-2 sensor...");
  delay(20000);

  cleanAirValue = analogRead(MQ2_PIN);
  threshold = cleanAirValue + 50;

  Serial.print("Clean Air Value: ");
  Serial.println(cleanAirValue);
  Serial.print("Threshold: ");
  Serial.println(threshold);
}

// ---------- LOOP ----------
void loop() {
  WiFiClient client = server.available();
  int sensorValue = analogRead(MQ2_PIN);
  String status = (sensorValue > threshold) ? "UNSAFE" : "SAFE";

  if (client) {
    String request = client.readStringUntil('\r');
    client.flush();

    if (request.indexOf("GET /data") >= 0) {
      client.println("HTTP/1.1 200 OK");
      client.println("Content-Type: application/json");
      client.println("Connection: close");
      client.println();
      client.println("{\"value\":" + String(sensorValue) +
                     ",\"status\":\"" + status + "\"}");
    }

    client.stop();
  }

  delay(200);
}
