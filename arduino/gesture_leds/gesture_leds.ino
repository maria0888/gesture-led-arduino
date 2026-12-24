// Controle de LEDs por gestos da mao
// Recebe um comando de 1 byte pela serial (9600 baud), enviado pelo script de visao:
//   'G' -> pisca o LED verde      (indicador estendido)
//   'Y' -> pisca o LED amarelo    (anelar estendido)
//   'A' -> verde e amarelo alternados (os dois estendidos)
//   'O' -> apaga tudo             (nenhum dos dois)

const uint8_t PIN_GREEN = 9;
const uint8_t PIN_YELLOW = 10;
const unsigned long BLINK_MS = 250;
const unsigned long TIMEOUT_MS = 1500;   // sem comando por 1,5 s: apaga (falha segura)

char mode = 'O';
bool phase = false;
unsigned long lastToggle = 0;
unsigned long lastCommand = 0;

void setup() {
  pinMode(PIN_GREEN, OUTPUT);
  pinMode(PIN_YELLOW, OUTPUT);
  Serial.begin(9600);
}

void apply() {
  switch (mode) {
    case 'G': digitalWrite(PIN_GREEN, phase);  digitalWrite(PIN_YELLOW, LOW);    break;
    case 'Y': digitalWrite(PIN_GREEN, LOW);    digitalWrite(PIN_YELLOW, phase);  break;
    case 'A': digitalWrite(PIN_GREEN, phase);  digitalWrite(PIN_YELLOW, !phase); break;
    default:  digitalWrite(PIN_GREEN, LOW);    digitalWrite(PIN_YELLOW, LOW);    break;
  }
}

void loop() {
  while (Serial.available() > 0) {
    char c = Serial.read();
    if (c == 'G' || c == 'Y' || c == 'A' || c == 'O') {
      if (c != mode) { mode = c; phase = true; lastToggle = millis(); }
      lastCommand = millis();
    }
  }
  unsigned long now = millis();
  if (now - lastCommand > TIMEOUT_MS) mode = 'O';
  if (now - lastToggle >= BLINK_MS) { phase = !phase; lastToggle = now; }
  apply();
}
