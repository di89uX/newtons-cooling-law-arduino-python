#include <OneWire.h>
#include <DallasTemperature.h>

// Data wire is connected to pin 2 (change if different)
#define ONE_WIRE_BUS 2

OneWire oneWire(ONE_WIRE_BUS);
DallasTemperature sensors(&oneWire);

void setup() {
  Serial.begin(9600);
  sensors.begin();
}

void loop() {
  sensors.requestTemperatures();
  float tempC = sensors.getTempCByIndex(0);

  // Check if sensor reading is valid
  if (tempC == DEVICE_DISCONNECTED_C) {
    Serial.println("Error: Temperature sensor not found!");
    delay(1000);
    return;
  }

  // Send temperature value to Serial Plotter
  Serial.print("Temperature: ");
  Serial.println(tempC);

  delay(1000);  // Send data every 1 second
}
  sensors.requestTemperatures();
  float tempC = sensors.getTempCByIndex(0);

  // Check if sensor reading is valid
  if (tempC == DEVICE_DISCONNECTED_C) {
    Serial.println("Error: Temperature sensor not found!");
    delay(1000);
    return;
  }

  // ... rest of your loop code ...
}
  // Send temperature value to Serial Plotter
  Serial.print("Temperature: ");
  Serial.println(tempC);

  delay(1000);  // Send data every 1 second
}
