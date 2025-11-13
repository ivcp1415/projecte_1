int led = 32;
int brunzidor = 33;

void setup() {
  // put your setup code here, to run once:
  Serial.begin(9600);
  setupRFID();
  setupWifi();
  setupAWS();
  pinMode(led, OUTPUT);
  pinMode(brunzidor, OUTPUT);
}

void loop() {
  // put your main code here, to run repeatedly:
  checkRFID();
  checkWifi();
  checkAWS();
  getTag();
}
