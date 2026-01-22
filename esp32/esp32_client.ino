// trabalho_final/esp32/esp32_client.ino
// Código para o ESP32 atuar como cliente TCP, enviando dados simulados
// e controlando o display OLED integrado.

#include <WiFi.h>
#include <WiFiClient.h>
#include <ArduinoJson.h> // Necessário para manipulação de JSON

// Bibliotecas para o Display OLED SSD1306 (I2C)
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

// ------------------------------------------------------------------
// CONFIGURAÇÕES DO DISPLAY OLED
// ------------------------------------------------------------------
#define SCREEN_WIDTH 128 // Largura do display OLED, em pixels
#define SCREEN_HEIGHT 64 // Altura do display OLED, em pixels (ou 32, dependendo do modelo)
#define OLED_RESET -1    // Pino de reset do OLED (ou -1 se compartilhado com o ESP32)
#define SCREEN_ADDRESS 0x3C // Endereço I2C do display (0x3C ou 0x3D)

// Pinos I2C (Comuns para placas com OLED integrado)
#define SDA_PIN 5 // GPIO 4 (SDA) é comum para este tipo de placa
#define SCL_PIN 4// GPIO 5 (SCL) é o pino mais provável para o modelo HW-724

// Inicializa o display
Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, OLED_RESET);

// ------------------------------------------------------------------
// CONFIGURAÇÕES DO WIFI E SERVIDOR
// **ATENÇÃO:** O usuário deve alterar estas configurações
// ------------------------------------------------------------------
const char* ssid = "VIVOFIBRA-0000----------------------";        // Nome da sua rede Wi-Fi
const char* password = "minha_senha--------------------";// ---------------------------------------------------------------------------COLOCAR SENHA
const char* serverIp = "192.168.15.14";    // IP do computador onde o server_tcp.py está rodando
const int serverPort = 5000;              // Porta do servidor TCP (deve ser a mesma do server_tcp.py)

// Objeto cliente TCP
WiFiClient client;

// Variáveis de controle de tempo para envio periódico
unsigned long lastSendTime = 0;
const long sendInterval = 2000; // Enviar a cada 2000 milissegundos (2 segundos)

// Variáveis de simulação de dados
float simulatedTemp = 25.0;
float simulatedHum = 60.0;

// ------------------------------------------------------------------
// FUNÇÕES DE DISPLAY
// ------------------------------------------------------------------

void displayMessage(const String& title, const String& line1, const String& line2) {
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);
  
  // Título
  display.setCursor(0, 0);
  display.print(title);
  
  // Linha 1
  display.setCursor(0, 16);
  display.setTextSize(2);
  display.print(line1);
  
  // Linha 2
  display.setCursor(0, 40);
  display.setTextSize(2);
  display.print(line2);
  
  display.display();
}

void displayOff() {
  display.clearDisplay();
  display.display();
}

// ------------------------------------------------------------------
// SETUP
// ------------------------------------------------------------------
void setup() {
  Serial.begin(115200);
  
  // Inicializa o I2C com os pinos corretos
  Wire.begin(SDA_PIN, SCL_PIN);

  // Inicializa o display
  if(!display.begin(SSD1306_SWITCHCAPVCC, SCREEN_ADDRESS)) {
    Serial.println(F("ERRO: Falha ao iniciar o display SSD1306. Verifique as conexões I2C."));
    for(;;); // Loop infinito em caso de falha
  }
  
  display.display(); // Mostra o buffer (deve estar vazio)
  delay(2000); // Pausa para ver o logo
  
  displayMessage("INICIANDO...", "Conectando", "WiFi...");

  Serial.println();
  Serial.print("Conectando-se a ");
  Serial.println(ssid);

  // Inicia a conexão Wi-Fi
  WiFi.begin(ssid, password);

  // Espera a conexão Wi-Fi
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println("");
  Serial.println("WiFi conectado!");
  Serial.print("Endereço IP do ESP32: ");
  Serial.println(WiFi.localIP());
  
  displayMessage("WIFI OK!", "IP:", WiFi.localIP().toString());
  delay(2000);
}

// ------------------------------------------------------------------
// FUNÇÕES DE COMUNICAÇÃO
// ------------------------------------------------------------------

void reconnectToServer() {
  // Tenta reconectar ao servidor TCP
  Serial.print("Tentando conectar ao servidor em ");
  Serial.print(serverIp);
  Serial.print(":");
  Serial.println(serverPort);
  
  displayMessage("SERVIDOR", "Tentando", "Conectar...");

  if (client.connect(serverIp, serverPort)) {
    Serial.println("Conectado ao servidor!");
    displayMessage("SERVIDOR", "CONECTADO!", "Pronto.");
    // Envia uma mensagem de identificação inicial (simulando o /nick)
    String initialMsg = "[ESP32] Conectado e pronto para enviar dados.";
    client.print(initialMsg);
  } else {
    Serial.println("Falha na conexão com o servidor.");
    displayMessage("SERVIDOR", "FALHA!", "Reconectando...");
  }
}

void sendSimulatedData() {
  // Simula a variação dos dados
  simulatedTemp += 0.1 * (random(0, 3) - 1); // Variação de -0.1, 0 ou +0.1
  simulatedHum += 0.5 * (random(0, 3) - 1);
  
  // Limita os valores para simulação
  if (simulatedTemp > 30.0) simulatedTemp = 30.0;
  if (simulatedTemp < 20.0) simulatedTemp = 20.0;
  if (simulatedHum > 70.0) simulatedHum = 70.0;
  if (simulatedHum < 50.0) simulatedHum = 50.0;

  // Cria o objeto JSON
  StaticJsonDocument<200> doc;
  doc["type"] = "data";
  doc["from"] = "esp32";
  
  JsonObject payload = doc["payload"].to<JsonObject>();
  payload["temp"] = serialized(String(simulatedTemp, 1)); // Formata com 1 casa decimal
  payload["hum"] = serialized(String(simulatedHum, 1));

  // Serializa o JSON para uma string
  String jsonString;
  serializeJson(doc, jsonString);

  // Envia a mensagem formatada com o nickname [ESP32]
  String fullMessage = "[ESP32] " + jsonString;
  
  client.print(fullMessage);
  Serial.print("Dados enviados: ");
  Serial.println(fullMessage);
  
  // Atualiza o display com os dados
  displayMessage("TELEMETRIA", "Temp: " + String(simulatedTemp, 1) + " C", "Hum: " + String(simulatedHum, 1) + " %");
}

void handleServerCommands() {
  // Verifica se há dados disponíveis para leitura
  while (client.available()) {
    String command = client.readStringUntil('\n'); // Lê a string até a quebra de linha
    command.trim(); // Remove espaços em branco no início e fim

    Serial.print("Comando recebido: ");
    Serial.println(command);

    // Processa os comandos led_on e led_off
    if (command.indexOf("led_on") != -1) {
      // O comando led_on agora liga a tela e mostra uma mensagem
      display.ssd1306_command(SSD1306_DISPLAYON); // Liga o display (se estava desligado)
      displayMessage("COMANDO", "TELA LIGADA", "Recebido!");
      Serial.println("TELA ON - Acionada!");
      // Envia confirmação
      client.print("[ESP32] TELA ligada com sucesso.");
    } else if (command.indexOf("led_off") != -1) {
      // O comando led_off agora apaga a tela
      displayOff();
      display.ssd1306_command(SSD1306_DISPLAYOFF); // Desliga o display
      Serial.println("TELA OFF - Acionada!");
      // Envia confirmação
      client.print("[ESP32] TELA desligada com sucesso.");
    }
    // Ignora outros comandos, como mensagens de chat
  }
}

// ------------------------------------------------------------------
// LOOP
// ------------------------------------------------------------------
void loop() {
  // 1. Verifica a conexão Wi-Fi
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("WiFi desconectado. Tentando reconectar...");
    displayMessage("WIFI", "DESCONECTADO", "Reconectando...");
    delay(1000);
    setup(); // Chama setup para tentar reconectar
    return;
  }

  // 2. Verifica a conexão com o servidor
  if (!client.connected()) {
    Serial.println("Servidor desconectado. Tentando reconectar...");
    reconnectToServer();
    // Não prossegue com o loop até que a conexão seja estabelecida
    delay(1000); 
    return;
  }

  // 3. Envia dados simulados periodicamente
  unsigned long currentMillis = millis();
  if (currentMillis - lastSendTime >= sendInterval) {
    lastSendTime = currentMillis;
    sendSimulatedData();
  }

  // 4. Trata comandos recebidos do servidor
  handleServerCommands();
}