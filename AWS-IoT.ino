#include "secrets.h"
#include <WiFiClientSecure.h>
#include <MQTTClient.h>
#include <ArduinoJson.h>
#include "WiFi.h"

// The MQTT topics that this device should publish/subscribe
#define AWS_IOT_SUBSCRIBE_TOPIC "esp32/sub"
#define AWS_IOT_TOPIC "nfc/tags"
WiFiClientSecure net = WiFiClientSecure();
MQTTClient client = MQTTClient(256);
#define ledPin 32
void connectAWS()
{
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  Serial.println("Connecting to Wi-Fi");
  while (WiFi.status() != WL_CONNECTED){
    delay(500);
    Serial.print(".");
  }
  // Configure WiFiClientSecure to use the AWS IoT device credentials
  net.setCACert(AWS_CERT_CA);
  net.setCertificate(AWS_CERT_CRT);
  net.setPrivateKey(AWS_CERT_PRIVATE);
  // Connect to the MQTT broker on the AWS endpoint we defined earlier
  client.begin(AWS_IOT_ENDPOINT, 8883, net);
  // Create a message handler
  client.onMessage(messageHandler);
  Serial.print("Connecting to AWS IOT");
  while (!client.connect(THINGNAME)) {
    Serial.print(".");
    delay(100);
  }
  if(!client.connected()){
    Serial.println("AWS IoT Timeout!");
    return;
  }
  // Subscribe to a topic
  client.subscribe(AWS_IOT_SUBSCRIBE_TOPIC);
  Serial.println("AWS IoT Connected!");
}
void messageHandler(String &topic, String &payload) {
  Serial.println("incoming: " + topic + " - " + payload);
  StaticJsonDocument<200> doc;
  deserializeJson(doc, payload);
  int message = doc["led"];
  Serial.println(message);
  if (message == 1)
  {
    digitalWrite(ledPin, HIGH);
    Serial.println("Turn on led");
  }
  else if (message == 0)
  {
    digitalWrite(ledPin, LOW);
    Serial.println("Turn off led");
  }
}
void setupAWS() {
  Serial.begin(115200);
  connectAWS();
  pinMode(ledPin, OUTPUT);
  digitalWrite(ledPin, LOW);
}
void checkAWS() {
  client.loop();
}

void PublicaTag(String tagID) {
  // Create JSON document
  StaticJsonDocument<200> doc;
  doc["tagId"] = tagID;
  doc["timestamp"] = millis();
  
  // Serialize JSON to string
  char jsonBuffer[200];
  serializeJson(doc, jsonBuffer);
  
  // Publish to AWS IoT
  if (client.publish(AWS_IOT_TOPIC, jsonBuffer)) {
    Serial.println("Tag published to AWS IoT: " + tagID);
    digitalWrite(led, HIGH);
    tone(brunzidor, 2500);
    delay(200);
  } else {
    Serial.println("Failed to publish tag");
  }
  
  digitalWrite(led,LOW);
  noTone(brunzidor);

}
