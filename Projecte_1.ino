
void setup() {
  // put your setup code here, to run once:
  Serial.begin(9600);
  setupRFID();
  setupWifi();
  setupAWS();
}

void loop() {
  // put your main code here, to run repeatedly:
  checkRFID();
  checkWifi();
  checkAWS();
  getTag();
}
