// Arduino Finger Counter + Video Trigger
const int lampu[] = {2, 3, 4, 5, 6};  // Pin LED / Relay (ubah kalau beda)

void setup() {
  Serial.begin(9600);
  
  for(int i = 0; i < 5; i++) {
    pinMode(lampu[i], OUTPUT);
    digitalWrite(lampu[i], LOW);
  }
  
  Serial.println("Arduino siap - Gesture Control");
}

void loop() {
  if (Serial.available() > 0) {
    int jumlah = Serial.parseInt();   // Terima angka 0-5
    
    // Matikan semua dulu
    for(int i = 0; i < 5; i++) {
      digitalWrite(lampu[i], LOW);
    }
    
    // Nyalakan sesuai jumlah jari
    for(int i = 0; i < jumlah; i++) {
      if(i < 5) digitalWrite(lampu[i], HIGH);
    }
    
    // Echo ke Python
    Serial.print("Lampu nyala: ");
    Serial.println(jumlah);
  }
  delay(50);
}