#include <WiFi.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>
#include <WiFiManager.h>  // Thư viện WiFiManager: https://github.com/tzapu/WiFiManager
#include <HTTPClient.h>
#include <PubSubClient.h>
#include <WifiClientSecure.h>
#include <ArduinoJson.h>

LiquidCrystal_I2C LCD(0x27, 16, 2);

// MQTT Broker (HiveMQ Cloud Free Tier - có credential)
const char* mqtt_server = "<MQTT_BROKER_URL>"; // Đổi sang tên cluster bạn được cấp
const int   mqtt_port   = 8883; // Port TLS
const char* mqtt_user = "<MQTT_USERNAME>";
const char* mqtt_pass = "<MQTT_PASSWORD>";

// Product Secret Code - hardcoded for verification
const char* PRODUCT_SECRET_CODE = "<PRODUCT_SECRET_CODE>";


WiFiClientSecure wifiClient;
PubSubClient mqttClient(wifiClient);


void mqttCallback(char* topic, byte* payload, unsigned int length) {
  String topicStr = String(topic);
  
  Serial.print("MQTT msg ["); Serial.print(topic); Serial.print("]: ");
  for (unsigned int i = 0; i < length; i++) Serial.print((char)payload[i]);
  Serial.println();
  
  if (topicStr == "app/command") {
    Serial.println("Command!");
  }
  else if (topicStr == "app/trigger") {
    Serial.println("Trigger!");
  }
  else if (topicStr == "app/verify_secret") {
    // Parse JSON payload to get the secret code verification request
    StaticJsonDocument<300> doc;
    DeserializationError error = deserializeJson(doc, payload, length);
    
    if (error) {
      Serial.print("JSON parsing failed: ");
      Serial.println(error.c_str());
      return;
    }
    
    String receivedSecret = doc["secret_code"];
    String requestId = doc["request_id"];
    
    // Verify secret code
    bool isValid = (receivedSecret == String(PRODUCT_SECRET_CODE));
    
    // Send response back with the same request_id
    StaticJsonDocument<200> responseDoc;
    responseDoc["request_id"] = requestId;
    responseDoc["valid"] = isValid;
    responseDoc["device_id"] = "ESP32-GAYPetFeeder-001";
    responseDoc["timestamp"] = millis();
    
    String response;
    serializeJson(responseDoc, response);
    
    mqttClient.publish("app/verify_response", response.c_str());
    
    Serial.print("Secret verification for request ");
    Serial.print(requestId);
    Serial.print(": ");
    Serial.println(isValid ? "VALID" : "INVALID");
  }
  else if (topicStr == "app/ping_device") {
    // Parse JSON payload to get the ping request
    StaticJsonDocument<200> doc;
    DeserializationError error = deserializeJson(doc, payload, length);
    
    if (error) {
      Serial.print("JSON parsing failed: ");
      Serial.println(error.c_str());
      return;
    }
    
    String requestId = doc["request_id"];
    
    // Send ping response back with device information
    StaticJsonDocument<250> responseDoc;
    responseDoc["request_id"] = requestId;
    responseDoc["device_id"] = "ESP32-GAYPetFeeder-001";
    responseDoc["status"] = "online";
    responseDoc["timestamp"] = millis();
    responseDoc["uptime"] = millis() / 1000;
    responseDoc["type"] = "ping_response";
    
    String response;
    serializeJson(responseDoc, response);
    
    mqttClient.publish("app/ping_response", response.c_str());
    
    Serial.print("Ping response sent for request: ");
    Serial.println(requestId);
  }
}

// Function to validate secret code locally (for HTTP requests)
bool validateSecretCode(String secretCode) {
  return (secretCode == String(PRODUCT_SECRET_CODE));
}

// Reconnect và subscribe
void mqttReconnect() {
  while (!mqttClient.connected()) {
    Serial.print("Connecting to MQTT...");
    if (mqttClient.connect("ESP32Client-GAYPetFeeder", mqtt_user, mqtt_pass)) {
      Serial.println(" connected");
      mqttClient.subscribe("app/command");  // Thay topic của bạn
      mqttClient.subscribe("app/trigger");
      mqttClient.subscribe("app/verify_secret");  // Subscribe to secret verification topic
      mqttClient.subscribe("app/ping_device");  // Subscribe to ping requests
    } else {
      Serial.print(" failed, rc="); Serial.print(mqttClient.state());
      Serial.println(" retry in 5s");
      delay(5000);
    }
  }
}

void spinner() {
  static int8_t counter = 0;
  const char* glyphs = "\xa1\xa5\xdb";
  LCD.setCursor(15, 1);
  LCD.print(glyphs[counter++]);
  if (counter == strlen(glyphs)) {
    counter = 0;
  }
}

void printLocalTime() {
  struct tm timeinfo;
  if (!getLocalTime(&timeinfo)) {
    LCD.setCursor(0, 1);
    LCD.print("Time Err       ");
    return;
  }

  LCD.setCursor(0, 0);
  LCD.printf("%02d:%02d:%02d   ", timeinfo.tm_hour, timeinfo.tm_min, timeinfo.tm_sec);

  LCD.setCursor(0, 1);
  LCD.printf("%02d/%02d/%04d   ", timeinfo.tm_mday, timeinfo.tm_mon + 1, timeinfo.tm_year + 1900);
}

void testHttp() {
  if (WiFi.status() == WL_CONNECTED) {
    HTTPClient http;

    http.begin("https://example.com");  // URL thay thế

    int httpCode = http.GET();  // Gửi GET request

    Serial.print("HTTP Response code: ");
    Serial.println(httpCode);

    if (httpCode > 0) {
      String payload = http.getString();  // Lấy nội dung trả về
      Serial.println("Response:");
      Serial.println(payload);
    } else {
      Serial.print("HTTP request failed, error: ");
      Serial.println(http.errorToString(httpCode));
    }

    http.end();
  } else {
    Serial.println("WiFi not connected!");
  }
}

void setup() {
  Serial.begin(115200);

  LCD.init();
  LCD.backlight();
  LCD.setCursor(0, 0);
  LCD.print("WiFi Manager");
  LCD.setCursor(0, 1);
  LCD.print("Starting...");

  // WiFiManager instance
  WiFiManager wm;

  // Tùy chọn: reset WiFi nếu cần
  wm.resetSettings();

  // Giao diện cấu hình: SSID AP sẽ là "ESP32-Config"
  bool res;
  res = wm.autoConnect("ESP32-Config");

  if (!res) {
    Serial.println("Failed to connect.");
    LCD.clear();
    LCD.setCursor(0, 0);
    LCD.print("Connect failed");
    ESP.restart();
  }

  Serial.println("WiFi connected!");
  Serial.print("IP: ");
  Serial.println(WiFi.localIP());

  LCD.clear();
  LCD.setCursor(0, 0);
  LCD.print("Connected!");
  LCD.setCursor(0, 1);
  LCD.print(WiFi.localIP());

  delay(2000);  // Chờ người dùng xem IP
  wifiClient.setInsecure();
  mqttClient.setServer(mqtt_server, mqtt_port);
  mqttClient.setCallback(mqttCallback);
  mqttClient.setKeepAlive( 90 );
  mqttReconnect();
  
  // Send device online status
  StaticJsonDocument<100> statusDoc;
  statusDoc["device_id"] = "ESP32-GAYPetFeeder-001";
  statusDoc["status"] = "online";
  statusDoc["timestamp"] = millis();
  
  String statusMessage;
  serializeJson(statusDoc, statusMessage);
  mqttClient.publish("app/device_status", statusMessage.c_str());
  
  Serial.println("Device status sent: online");
}

void loop() {
  if (!mqttClient.connected()) mqttReconnect();
  mqttClient.loop();
  
  // Send periodic status update every 30 seconds
  static unsigned long lastStatusUpdate = 0;
  if (millis() - lastStatusUpdate > 30000) {
    StaticJsonDocument<100> statusDoc;
    statusDoc["device_id"] = "ESP32-GAYPetFeeder-001";
    statusDoc["status"] = "online";
    statusDoc["timestamp"] = millis();
    statusDoc["uptime"] = millis() / 1000;
    
    String statusMessage;
    serializeJson(statusDoc, statusMessage);
    mqttClient.publish("app/device_status", statusMessage.c_str());
    
    lastStatusUpdate = millis();
  }
}
