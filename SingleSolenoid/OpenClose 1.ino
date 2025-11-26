int solenoidPin = 4;

void setup() {
  Serial.begin(9600);     
  pinMode(solenoidPin, OUTPUT);
  digitalWrite(solenoidPin, LOW);  // Ensure solenoid starts open
}

void loop() {
  String input = Serial.readString();  // Read user input from the Serial Monitor
    
    // If user enters "o", open the solenoid
  if (input == 'o') {
    Serial.println("Opening solenoid valve...");
    digitalWrite(solenoidPin, LOW);   // Open solenoid valve (normally open)
  }
    // If user enters "c", close the solenoid
  else if (input == 'c') {
    Serial.println("Closing solenoid valve...");
    digitalWrite(solenoidPin, HIGH);  // Close solenoid valve (normally open)
    }
    
  else {
    Serial.println("Invalid command. Use 'open' or 'close'.");
    delay(2000);
  }
}
    

