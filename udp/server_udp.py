# trabalho_final/udp/server_udp.py
import socket
import threading
import sys
import time

# Configurações do Servidor
HOST = '192.168.15.14' # Aceita conexões de qualquer IP (Corrigido de '192.168.15.14')
PORT = 5001      # Porta para o servidor UDP

clients = {}
# Lock para garantir acesso seguro ao dicionário de clientes
clients_lock = threading.Lock()

# Socket global para o servidor
server_socket = None

def broadcast(message, sender_address=None):
    global server_socket
    if server_socket is None:
        print("[ERRO] Socket do servidor não inicializado.")
        return


    
    with clients_lock:
        addresses = list(clients.keys())
    
    for address in addresses:
        if address != sender_address:
            try:
                # O servidor envia a mensagem codificada em UTF-8
                server_socket.sendto(message.encode('utf-8'), address)
            except Exception as e:
                print(f"[ERRO] Falha ao enviar para {address}: {e}")

def start_server():
    """
    Inicia o servidor UDP principal.
    """
    global server_socket
    try:
        # Cria o socket UDP (AF_INET para IPv4, SOCK_DGRAM para UDP)
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((HOST, PORT))
        
        print(f"[*] Servidor UDP escutando em {HOST}:{PORT}")
        print("[*] Aguardando mensagens...")

        while True:
            try:
                # Recebe dados e o endereço do remetente (buffer de 4096 bytes)
                data, address = server_socket.recvfrom(4096)
                
                message = data.decode('utf-8').strip()
                
                # Log da mensagem recebida
                nickname = clients.get(address, 'Desconhecido')
                print(f"[LOG] Recebido de {address} ({nickname}): {message}")
                
                # 1. Comando /nick
                if message.lower().startswith('/nick '):
                    # Extrai o novo nickname
                    new_nick = message[6:].strip()
                    if new_nick:
                        with clients_lock:
                            # Registra ou atualiza o cliente
                            old_nick = clients.get(address, 'Novo Cliente')
                            clients[address] = new_nick
                        
                        system_message = f"[SISTEMA] Cliente {old_nick} ({address[0]}:{address[1]}) agora é {new_nick}."
                        print(system_message)
                        broadcast(system_message)
                        server_socket.sendto(f"[SISTEMA] Seu nome agora é: {new_nick}".encode('utf-8'), address)
                    continue # Não retransmite o comando /nick
                
                # 2. Comando /sair
                elif message.lower() == '/sair':
                    with clients_lock:
                        if address in clients:
                            nickname = clients.pop(address)
                            system_message = f"[SISTEMA] Cliente {nickname} ({address[0]}:{address[1]}) desconectou."
                            print(system_message)
                            # Notifica os demais clientes sobre a desconexão
                            broadcast(system_message)
                    continue 
                
                # 3. Comando /bench
                elif message.lower().startswith('/bench '):
                    parts = message.split(' ', 2)
                    size = len(data) # Tamanho real dos dados recebidos
                    
                    nickname = clients.get(address, 'Desconhecido')
                    print(f"[LOG] Benchmark de {size} bytes recebido de {nickname} ({address}).")
                    server_socket.sendto(f"[SISTEMA] Benchmark de {size} bytes recebido.".encode('utf-8'), address)
                    
                    continue
                
                # 4. Mensagem normal
                else:
                    # Verifica se o cliente está registrado
                    if address not in clients:
                        server_socket.sendto("[SISTEMA] Por favor, use /nick <nome> para se identificar antes de enviar mensagens.".encode('utf-8'), address)
                        continue
                        
                    formatted_message = f"<{nickname}> {message}"
                    
                    # Retransmite a mensagem para os demais clientes
                    broadcast(formatted_message, address)

            except Exception as e:
                print(f"[ERRO] Erro no loop principal do servidor UDP: {e}")
                
    except KeyboardInterrupt:
        print("\n[SISTEMA] Servidor encerrado pelo usuário.")
    except Exception as e:
        print(f"[ERRO] Falha ao iniciar o servidor: {e}")
    finally:
        if server_socket:
            server_socket.close()
        sys.exit(0)

if __name__ == "__main__":
    start_server()