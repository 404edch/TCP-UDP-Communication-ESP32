# Networking Communication Project

A comprehensive networking project demonstrating TCP and UDP communication protocols with Python servers/clients and ESP32 IoT integration.

## 📁 Project Structure

```
trabalho_final/
├── esp32/
│   └── esp32_client.ino          # ESP32 client with OLED display integration
├── tcp/
│   ├── server_tcp.py             # TCP server (multi-threaded)
│   ├── client_tcp.py             # TCP client
│   └── client_tcp2.py            # Alternative TCP client
├── udp/
│   ├── server_udp.py             # UDP server
│   ├── client_udp.py             # UDP client
└── README.md
```

## 🎯 Project Overview

This project demonstrates real-time bidirectional communication across different protocols and platforms:

- **TCP Module**: Reliable, connection-oriented communication with multi-client support
- **UDP Module**: Fast, connectionless communication ideal for IoT devices
- **ESP32 Integration**: IoT client with WiFi connectivity and OLED display output

## 🔧 Components

### ESP32 Client (`esp32/esp32_client.ino`)

An Arduino sketch for the ESP32 microcontroller that:
- Connects to WiFi network
- Acts as a TCP client
- Sends simulated sensor data (temperature, humidity) at 2-second intervals
- Displays status on an integrated SSD1306 OLED display (128x64)
- Communicates with the TCP server using JSON format

**Requirements:**
- ESP32 development board
- SSD1306 OLED display (I2C interface)
- WiFi network access
- Arduino IDE with ESP32 board support
- Libraries: `WiFi`, `ArduinoJson`, `Adafruit_SSD1306`, `Adafruit_GFX`

**Configuration:**
Edit these fields in the sketch:
```cpp
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_PASSWORD";
const char* serverIp = "192.168.15.14";  // Server IP address
const int serverPort = 5000;              // Server port
```

### TCP Module

#### Server (`tcp/server_tcp.py`)

Multi-threaded TCP server that:
- Listens on `192.168.15.14:5000` (configurable)
- Handles multiple simultaneous client connections
- Broadcasts messages to all connected clients
- Supports commands: `/sair` (disconnect), `/nick` (set nickname), `/bench` (bandwidth test)
- Thread-safe client management with locking

**Features:**
- Persistent socket connections
- Welcome messages for new clients
- System notifications for client join/leave events
- Benchmark support for performance testing

#### Client (`tcp/client_tcp.py` / `tcp/client_tcp2.py`)

Interactive TCP client that:
- Connects to the TCP server
- Sends and receives messages in real-time
- Supports commands:
  - `/nick <name>` - Set or change nickname
  - `/bench <bytes>` - Send benchmark data
  - `/sair` - Disconnect and exit
- Multi-threaded for simultaneous sending and receiving
- Measures bandwidth performance

**Usage:**
```bash
python client_tcp.py
> /nick MyName
> Hello everyone!
> /bench 1024
> /sair
```

### UDP Module

#### Server (`udp/server_udp.py`)

Connectionless UDP server that:
- Listens on `192.168.15.14:5001` (configurable)
- Handles multiple concurrent UDP clients
- Broadcasts messages to all registered clients
- Supports the same commands as TCP server
- Dynamic client registration via `/nick` command

#### Client (`udp/client_udp.py`)

Interactive UDP client that:
- Sends datagram messages to the UDP server
- Auto-registers with initial nickname
- Receives server broadcasts asynchronously
- Supports commands:
  - `/nick <name>` - Register or change nickname
  - `/bench <bytes>` - Send bandwidth test data
  - `/sair` - Disconnect
- Non-blocking receive with timeout handling

**Usage:**
```bash
python client_udp.py
> /nick MyName
> Hello via UDP!
> /bench 2048
> /sair
```

## 🚀 Getting Started

### Prerequisites

- Python 3.6+ (for TCP/UDP servers and clients)
- Arduino IDE with ESP32 support (for ESP32 client)
- Network connectivity between devices

### Installation

1. **Clone or download the project**
   ```bash
   git clone <repository-url>
   cd trabalho_final
   ```

2. **Install Python dependencies**
   - The project uses only Python standard library modules
   - No external packages required for TCP/UDP components

3. **ESP32 Setup**
   - Install Arduino IDE
   - Add ESP32 board support via Boards Manager
   - Install required libraries via Library Manager:
     - ArduinoJson
     - Adafruit SSD1306
     - Adafruit GFX Library
   - Update WiFi credentials in `esp32_client.ino`

### Running the Servers

#### TCP Server
```bash
python tcp/server_tcp.py
```
Expected output:
```
[*] Servidor TCP escutando em 192.168.15.14:5000
[*] Aguardando conexões...
```

#### UDP Server
```bash
python udp/server_udp.py
```
Expected output:
```
[*] Servidor UDP escutando em 192.168.15.14:5001
[*] Aguardando mensagens...
```

### Running the Clients

#### TCP Client
```bash
python tcp/client_tcp.py
```

#### UDP Client
```bash
python udp/client_udp.py
```

#### ESP32 Client
1. Upload `esp32_client.ino` to your ESP32 board
2. Open Serial Monitor to view debug information
3. Device will automatically connect to WiFi and TCP server

## 📊 Protocol Comparison

| Feature | TCP | UDP | ESP32 |
|---------|-----|-----|-------|
| Connection Type | Connection-oriented | Connectionless | TCP-based |
| Reliability | High (guaranteed delivery) | Low (best effort) | High |
| Speed | Slower | Faster | Moderate |
| Use Case | Messaging, files | Real-time, IoT | Sensor data |
| Multi-client | Yes (threaded) | Yes (stateless) | Single connection |

## 🧪 Testing & Benchmarking

The `/bench` command sends data of specified size to measure bandwidth:

**TCP Benchmark:**
```
> /bench 1024
[SISTEMA] Iniciando benchmark TCP de 1024 bytes...
[SISTEMA] Envio de 1024 bytes concluído em 0.0012 segundos.
```

**UDP Benchmark:**
```
> /bench 2048
[SISTEMA] Iniciando benchmark UDP de 2048 bytes...
```

## 📝 Commands Reference

### Common Commands (TCP & UDP)

| Command | Example | Description |
|---------|---------|-------------|
| `/nick` | `/nick Alice` | Set or change nickname |
| `/bench` | `/bench 1024` | Send benchmark data (bytes) |
| `/sair` | `/sair` | Disconnect and exit |

### Regular Messages

Simply type any message and press Enter to broadcast to all connected clients.

## 🔌 Network Configuration

Default configuration:
- **Server Host:** `192.168.15.14` (adjust to your network)
- **TCP Port:** `5000`
- **UDP Port:** `5001`

To modify:
1. Edit server scripts: Change `HOST` and `PORT` variables
2. Update client scripts: Change `HOST` and `PORT` variables
3. Update ESP32 sketch: Change `serverIp` and `serverPort` constants

## 🐛 Troubleshooting

### Connection Issues
- Verify server is running on the correct port
- Check firewall settings allow the ports
- Ensure all devices are on the same network
- Verify IP addresses match across all scripts

### ESP32 Issues
- Check OLED display I2C address (0x3C or 0x3D)
- Verify WiFi credentials are correct
- Monitor serial output for debugging messages
- Check library installations in Arduino IDE

### Message Not Sending
- Ensure client is connected (check console output)
- Verify message format (avoid special characters)
- Check server is actively listening

## 📄 License

This project is created for educational purposes.

## 👥 Author

Created as a final project for network communication studies.

---

**Last Updated:** January 2026
