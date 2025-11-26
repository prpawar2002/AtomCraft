int solenoidPins[] = {3, 4, 5, 6, 7, 8};  // solenoid 1 to 6
int mspPin = 9; // No physical MSP present yet, this is a placeholder

void setup() {
  Serial.begin(9600);
  int solenoidCount = sizeof(solenoidPins) / sizeof(solenoidPins[0]);
  Serial.print("Number of solenoids connected: ");
  Serial.println(solenoidCount);
  for (int i = 0; i < 6; i++) {
    pinMode(solenoidPins[i], OUTPUT);
    digitalWrite(solenoidPins[i], HIGH);  // Start all solenoids open (HIGH)
  }
}

void loop() {
  if (Serial.available()) {
    String input = Serial.readStringUntil('\n');

    input.trim();

    if (input.length() == 2) {
      char action = input.charAt(0);
      int solenoidIndex = input.charAt(1) - '1';  // Convert '1'-'6' to 0-5 for array indices

      if (solenoidIndex >= 0 && solenoidIndex <= 5) {
        if (action == 'o') {
          Serial.print("Opening solenoid ");
          Serial.println(solenoidIndex + 1);
          digitalWrite(solenoidPins[solenoidIndex], LOW);
        } else if (action == 'c') {
          Serial.print("Closing solenoid ");
          Serial.println(solenoidIndex + 1);
          digitalWrite(solenoidPins[solenoidIndex], HIGH);
        } else {
          Serial.println("Invalid action. Use 'o1' to open or 'c1' to close.");
        }
      } else {
        Serial.println("Invalid solenoid number. Use 1-6.");
      }
    } else {
      Serial.println("Invalid command. Use format like 'o1', 'c2', etc.");
    }
  }
}
