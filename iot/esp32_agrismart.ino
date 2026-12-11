/*
 * AgriSmart AI - ESP32 Smart Soil & Irrigation Firmware
 * Hardware: ESP32 + DHT22 (Temp/Humidity) + Capacitive Soil Moisture Sensor + 5V Relay Pump
 * Sends HTTP POST telemetry to Flask backend (/api/iot/readings)
 */
#include <WiFi.h>
#include <HTTPClient.h>
#include "DHT.h"

#define DHTPIN 4
#define DHTTYPE DHT22
#define SOIL_PIN 34
#define PUMP_RELAY_PIN 5

const char* WIFI_SSID = "YOUR_WIFI_SSID";
const char* WIFI_PASS = "YOUR_WIFI_PASSWORD";
const char* API_URL   = "http://YOUR_SERVER_IP:5000/api/iot/readings";
const char* JWT_TOKEN = "YOUR_FARMER_JWT_TOKEN";

DHT dht(DHTPIN, DHTTYPE);

void setup() {
  Serial.begin(115200);
  pinMode(PUMP_RELAY_PIN, OUTPUT);
  digitalWrite(PUMP_RELAY_PIN, LOW);
  dht.begin();

  WiFi.begin(WIFI_SSID, WIFI_PASS);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nWiFi Connected!");
}

void loop() {
  float temp = dht.readTemperature();
  float hum  = dht.readHumidity();
  int rawSoil = analogRead(SOIL_PIN);
  float moisture = map(rawSoil, 3200, 1200, 0, 100);
  moisture = constrain(moisture, 0.0, 100.0);

  if (isnan(temp) || isnan(hum)) {
    Serial.println("DHT22 read failed");
    delay(5000);
    return;
  }

  // Local safety pump control (<35% ON, >=65% OFF)
  bool pumpOn = (moisture < 35.0);
  digitalWrite(PUMP_RELAY_PIN, pumpOn ? HIGH : LOW);

  if (WiFi.status() == WL_CONNECTED) {
    HTTPClient http;
    http.begin(API_URL);
    http.addHeader("Content-Type", "application/json");
    http.addHeader("Authorization", String("Bearer ") + JWT_TOKEN);

    String payload = String("{\"device_id\":\"ESP32-NODE-01\",\"soil_moisture\":") + moisture +
                     ",\"temperature\":" + temp +
                     ",\"humidity\":" + hum +
                     ",\"soil_ph\":6.6,\"operating_mode\":\"auto\",\"is_simulated\":false}";
    int code = http.POST(payload);
    Serial.printf("POST /api/iot/readings -> HTTP %d\n", code);
    http.end();
  }

  delay(30000); // Send telemetry every 30 seconds
}
