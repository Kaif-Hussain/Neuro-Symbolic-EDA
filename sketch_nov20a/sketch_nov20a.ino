#include <WiFi.h>
#include <HTTPClient.h>

// ==========================================
// 1. WI-FI & SERVER CONFIGURATION
// ==========================================
const char* ssid = "12345678";          // Must be 2.4 GHz Wi-Fi
const char* password = "12345678";
const char* serverUrl ="http://10.121.98.18:5000/api/esp32-config";

// ==========================================
// 2. PIN DEFINITIONS (Matches Your Wiring)
// ==========================================
// Push Buttons (Active-HIGH with external pull-down resistors to GND)
const int PIN_BTN_A = 34;  // MSB -> IC 74151 Pin 9 (S2) & IC 7447 Pin 2 (C)
const int PIN_BTN_B = 35;  // Mid -> IC 74151 Pin 10 (S1) & IC 7447 Pin 1 (B)
const int PIN_BTN_C = 19;  // LSB -> IC 74151 Pin 11 (S0) & IC 7447 Pin 7 (A)

// IC 74151 Data Inputs D0..D7 -> Pins {4, 3, 2, 1, 15, 14, 13, 12}
const int MUX_DATA_PINS[8] = {13, 12, 14, 27, 26, 25, 33, 32};

// Hardware Output Feedback (IC 74151 Pin 5 via 1k/2k voltage divider)
const int PIN_MUX_Y_FB = 18;

// Onboard Blue Status LED
const int PIN_STATUS_LED = 2;

// ==========================================
// 3. STATE VARIABLES
// ==========================================
int mux_bits[8] = {0, 0, 0, 0, 0, 0, 0, 0};
String lastPayload = "";
int lastIndex = -1;
int lastHwY = -1;
unsigned long lastPollTime = 0;
const unsigned long pollInterval = 2000; // Poll FastAPI every 2 seconds

void applyMintermsTo74151() {
  for (int i = 0; i < 8; i++) {
    digitalWrite(MUX_DATA_PINS[i], mux_bits[i] ? HIGH : LOW);
  }
}

void setup() {
  Serial.begin(115200);
  delay(500);

  // Configure Active-HIGH Pushbutton Inputs (External pull-downs installed)
  pinMode(PIN_BTN_A, INPUT);
  pinMode(PIN_BTN_B, INPUT);
  pinMode(PIN_BTN_C, INPUT);

  // Configure IC 74151 Data Lines (D0 - D7) as Outputs
  for (int i = 0; i < 8; i++) {
    pinMode(MUX_DATA_PINS[i], OUTPUT);
    digitalWrite(MUX_DATA_PINS[i], LOW);
  }

  // Configure Hardware Feedback Input & Status LED
  pinMode(PIN_MUX_Y_FB, INPUT);
  pinMode(PIN_STATUS_LED, OUTPUT);

  // Connect to Wi-Fi
  WiFi.begin(ssid, password);
  Serial.print("Connecting to Wi-Fi");
  while (WiFi.status() != WL_CONNECTED) {
    digitalWrite(PIN_STATUS_LED, !digitalRead(PIN_STATUS_LED));
    delay(300);
    Serial.print(".");
  }

  digitalWrite(PIN_STATUS_LED, HIGH);
  Serial.println("\nWi-Fi Connected!");
  Serial.print("ESP32 IP Address: ");
  Serial.println(WiFi.localIP());
}

void fetchLogicFromLaptop() {
  if (WiFi.status() == WL_CONNECTED) {
    HTTPClient http;
    http.begin(serverUrl);
    int httpCode = http.GET();

    if (httpCode == 200) {
      String payload = http.getString();
      payload.trim();

      if (payload.length() == 8 && payload != lastPayload) {
        lastPayload = payload;
        for (int i = 0; i < 8; i++) {
          mux_bits[i] = (payload.charAt(i) == '1') ? 1 : 0;
        }
        applyMintermsTo74151();
        lastIndex = -1; // Force immediate hardware verification log

        Serial.println("Updated IC 74151 Minterms (D0-D7): " + payload);

        // Blink onboard blue LED once to confirm sync
        digitalWrite(PIN_STATUS_LED, LOW);
        delay(80);
        digitalWrite(PIN_STATUS_LED, HIGH);
      }
    } else {
      Serial.println("Server Poll Error (HTTP Code): " + String(httpCode));
    }
    http.end();
  }
}

void loop() {
  // 1. Poll FastAPI every 2 seconds for newly compiled minterms
  if (millis() - lastPollTime >= pollInterval) {
    lastPollTime = millis();
    fetchLogicFromLaptop();
  }

  // 2. Read Active-HIGH button states (1 when pressed to 3V3, 0 when released)
  int a = digitalRead(PIN_BTN_A);
  int b = digitalRead(PIN_BTN_B);
  int c = digitalRead(PIN_BTN_C);

  // 3. Compute current minterm index (0 to 7) and read physical IC 74151 output Y
  int index = (a << 2) | (b << 1) | c;
  int expectedY = mux_bits[index];
  int hardwareY = digitalRead(PIN_MUX_Y_FB);

  // 4. Print verification status whenever buttons or hardware output change
  if (index != lastIndex || hardwareY != lastHwY) {
    lastIndex = index;
    lastHwY = hardwareY;

    Serial.printf("Inputs [A B C] = %d %d %d (m%d) | Expected Y: %d | Physical IC 74151 Y: %d -> %s\n",
                  a, b, c, index, expectedY, hardwareY,
                  (expectedY == hardwareY) ? "MATCH" : "MISMATCH");
  }

  delay(20);
}