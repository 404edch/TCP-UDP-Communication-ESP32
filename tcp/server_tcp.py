# trabalho_final/tcp/server_tcp.py
import socket
import threading
import sys
import time

# Configurações do Servidor
HOST = '192.168.15.14' # Aceita conexões de qualquer IP
PORT = 5000      # Porta sugerida para a integração com ESP32

# Lista para armazenar as conexões ativas (socket, address)
clients = []
clients_lock = threading.Lock()

def broadcast(message, sender_socket=None):

    with clients_lock:

        clients_copy = list(clients)
    
    for client_socket, client_address in clients_copy:
        if client_socket != sender_socket:
            try:
                # O servidor envia a mensagem codificada em UTF-8
                client_socket.sendall(message.encode('utf-8'))
            except:
                # Se houver erro no envio, o cliente é considerado desconectado
                remove_client(client_socket)

def remove_client(client_socket):
    with clients_lock:
        for i, (sock, addr) in enumerate(clients):
            if sock == client_socket:
                print(f"[LOG] Cliente {addr} desconectado.")
                # Notifica os demais clientes sobre a desconexão
                broadcast(f"[SISTEMA] Cliente {addr[0]}:{addr[1]} desconectou.", client_socket)
                # Fecha o socket e remove da lista
                sock.close()
                clients.pop(i)
                break

def handle_client(client_socket, client_address):
    print(f"[LOG] Nova conexão de {client_address}")
    # Envia uma mensagem de boas-vindas ao novo cliente
    client_socket.sendall("[SISTEMA] Conectado ao servidor TCP. Use /nick <nome> para se identificar.".encode('utf-8'))
    
    # Notifica os demais clientes sobre a nova conexão
    broadcast(f"[SISTEMA] Novo cliente {client_address[0]}:{client_address[1]} conectado.", client_socket)

    while True:
        try:
            # Recebe dados do cliente (buffer de 1024 bytes)
            data = client_socket.recv(1024)
            if not data:
                # Se não houver dados, o cliente desconectou
                break
            
            message = data.decode('utf-8')
            
            # Log da mensagem recebida
            print(f"[LOG] Recebido de {client_address}: {message.strip()}")
            
            # Verifica se é um comando
            if message.startswith('/sair'):
                break
            
            if message.startswith('/bench'):
                parts = message.split(' ', 2)
                if len(parts) == 3:
                    try:
                        size = int(parts[1])
                        # Apenas confirma o recebimento para o cliente que enviou
                        client_socket.sendall(f"[SISTEMA] Benchmark de {size} bytes recebido.".encode('utf-8'))
                        print(f"[LOG] Benchmark de {size} bytes recebido de {client_address}.")
                    except ValueError:
                        client_socket.sendall("[SISTEMA] Erro no formato do comando /bench.".encode('utf-8'))
                continue 
            
            # Retransmite a mensagem para os demais clientes
            broadcast(message, client_socket)

        except ConnectionResetError:
            # Erro comum quando o cliente fecha a conexão abruptamente
            break
        except Exception as e:
            print(f"[ERRO] Erro na thread do cliente {client_address}: {e}")
            break

    # Fora do loop, remove o cliente
    remove_client(client_socket)

def start_server():
    """
    Inicia o servidor TCP principal.
    """
    try:
        # Cria o socket TCP (AF_INET para IPv4, SOCK_STREAM para TCP)
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
        server.listen(5)
        
        print(f"[*] Servidor TCP escutando em {HOST}:{PORT}")
        print("[*] Aguardando conexões...")

        while True:
            # Aceita uma nova conexão
            client_socket, client_address = server.accept()
            
            # Adiciona o novo cliente à lista
            with clients_lock:
                clients.append((client_socket, client_address))
            
            # Inicia uma nova thread para lidar com o cliente
            client_handler = threading.Thread(target=handle_client, args=(client_socket, client_address))
            client_handler.daemon = True
            client_handler.start()

    except KeyboardInterrupt:
        print("\n[SISTEMA] Servidor encerrado pelo usuário.")
    except Exception as e:
        print(f"[ERRO] Falha ao iniciar o servidor: {e}")
    finally:
        # Fecha todos os sockets de clientes e o socket do servidor
        with clients_lock:
            for client_socket, _ in clients:
                client_socket.close()
        if 'server' in locals():
            server.close()
        sys.exit(0)

if __name__ == "__main__":
    start_server()
