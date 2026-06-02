/*
  JARVIS Arduino / ESP32 light and fan scaffold.

  Supported commands:
    LIGHT_ON
    LIGHT_OFF
    FAN_ON
    FAN_OFF
    SCENE:<name>

  Arduino: send commands over USB serial at 115200 baud.
  ESP32: serial works too; optional HTTP endpoint is enabled when WiFi connects.

  Keep this sketch simple first. Test pins manually before connecting real relays.
*/

#if defined(ESP32)
#include <WiFi.h>
#include <WebServer.h>

const char* WIFI_SSID = "YOUR_WIFI_SSID";
const char* WIFI_PASSWORD = "YOUR_WIFI_PASSWORD";
WebServer server(80);
#endif

#ifndef LED_BUILTIN
#define LED_BUILTIN 2
#endif

const int LIGHT_PIN = LED_BUILTIN;
const int FAN_PIN = 5;

String readSerialCommand() {
  if (!Serial.available()) {
    return "";
  }
  String command = Serial.readStringUntil('\n');
  command.trim();
  command.toUpperCase();
  return command;
}

String applyCommand(String command) {
  if (command == "LIGHT_ON") {
    digitalWrite(LIGHT_PIN, HIGH);
    return "OK LIGHT_ON";
  }
  if (command == "LIGHT_OFF") {
    digitalWrite(LIGHT_PIN, LOW);
    return "OK LIGHT_OFF";
  }
  if (command == "FAN_ON") {
    digitalWrite(FAN_PIN, HIGH);
    return "OK FAN_ON";
  }
  if (command == "FAN_OFF") {
    digitalWrite(FAN_PIN, LOW);
    return "OK FAN_OFF";
  }
  if (command.startsWith("SCENE")) {
    return "OK SCENE";
  }
  return "ERR UNKNOWN_COMMAND";
}

#if defined(ESP32)
void handleCommandRequest() {
  String command = server.arg("cmd");
  if (command.length() == 0 && server.hasArg("plain")) {
    String body = server.arg("plain");
    int marker = body.indexOf("command");
    if (marker >= 0) {
      int colon = body.indexOf(':', marker);
      int quote1 = body.indexOf('"', colon + 1);
      int quote2 = body.indexOf('"', quote1 + 1);
      if (quote1 >= 0 && quote2 > quote1) {
        command = body.substring(quote1 + 1, quote2);
      }
    }
  }
  command.trim();
  command.toUpperCase();
  String result = applyCommand(command);
  int status = result.startsWith("OK") ? 200 : 400;
  server.send(status, "text/plain", result);
}

void setupWifiServer() {
  if (String(WIFI_SSID) == "YOUR_WIFI_SSID") {
    Serial.println("WiFi skipped: set WIFI_SSID and WIFI_PASSWORD first.");
    return;
  }
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  unsigned long start = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - start < 10000) {
    delay(250);
  }
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("WiFi connection failed; serial control still works.");
    return;
  }
  server.on("/command", HTTP_ANY, handleCommandRequest);
  server.begin();
  Serial.print("HTTP control ready at http://");
  Serial.println(WiFi.localIP());
}
#endif

void setup() {
  pinMode(LIGHT_PIN, OUTPUT);
  pinMode(FAN_PIN, OUTPUT);
  digitalWrite(LIGHT_PIN, LOW);
  digitalWrite(FAN_PIN, LOW);
  Serial.begin(115200);
  Serial.println("JARVIS hardware scaffold ready.");
#if defined(ESP32)
  setupWifiServer();
#endif
}

void loop() {
  String command = readSerialCommand();
  if (command.length() > 0) {
    Serial.println(applyCommand(command));
  }
#if defined(ESP32)
  server.handleClient();
#endif
}
