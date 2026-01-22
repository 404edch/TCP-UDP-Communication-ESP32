# trabalho_final/udp/client_udp.py
import socket
import threading
import sys
import time
import base64
import os

# Configurações do Cliente
HOST = '192.168.15.14'
PORT = 5001    
NICKNAME = "Cliente" 

# Socket UDP
client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
# Define um timeout para o socket de recebimento
client_socket.settimeout(0.5) 

def receive_messages():
    """
    Thread responsável por receber e exibir mensagens do servidor.
    """
    while True:
        try:
            # Recebe dados do servidor
            data, server_address = client_socket.recvfrom(4096)
            
            message = data.decode('utf-8')
            
            # Exibe a mensagem recebida
            print(f"\n{message}\n> ", end="", flush=True)

        except socket.timeout:
            # Timeout é normal, apenas continua o loop
            continue
        except Exception as e:
            # print(f"[ERRO] Erro ao receber mensagem: {e}")
            break

def send_messages():
    global NICKNAME
    
    # Envia o comando /nick inicial para se registrar no servidor UDP
    initial_nick_message = f"/nick {NICKNAME}"
    client_socket.sendto(initial_nick_message.encode('utf-8'), (HOST, PORT))
    print(f"[SISTEMA] Tentando registrar nickname inicial: {NICKNAME}")
    
    # Loop principal para leitura de comandos e mensagens
    while True:
        try:
            # Lê a entrada do usuário
            message = input("> ")
            
            if not message:
                continue

            # 1. Comando /sair
            if message.lower() == '/sair':
                # Envia o comando de saída para o servidor
                client_socket.sendto(f"/sair".encode('utf-8'), (HOST, PORT))
                print("[SISTEMA] Desconectando...")
                break
            
            # 2. Comando /nick
            elif message.lower().startswith('/nick '):
                # Extrai o novo nickname
                new_nick = message[6:].strip()
                if new_nick:
                    # Envia o comando /nick para o servidor
                    client_socket.sendto(message.encode('utf-8'), (HOST, PORT))
                    NICKNAME = new_nick
                    # A confirmação virá do servidor e será exibida pela thread de recebimento
                else:
                    print("[SISTEMA] Uso: /nick <novo_nome>")
            
            # 3. Comando /bench
            elif message.lower().startswith('/bench '):
                try:
                    # Extrai o tamanho em bytes
                    size_bytes = int(message[7:].strip())
                    
                    if size_bytes <= 0:
                        print("[SISTEMA] O tamanho em bytes deve ser positivo.")
                        continue
                        
                    print(f"[SISTEMA] Iniciando benchmark UDP de {size_bytes} bytes...")
                    
                    # Gera um bloco de dados aleatórios (simulando dados reais)
                    data_to_send = b'a' * size_bytes
                    
                    # Codifica os dados em base64
                    encoded_data = base64.b64encode(data_to_send).decode('utf-8')
                    
                    # Monta a mensagem de comando para o servidor
                    command_message = f"/bench {size_bytes} {encoded_data}"
                    
                    start_time = time.time()
                    
                    # Envia o comando e os dados
                    client_socket.sendto(command_message.encode('utf-8'), (HOST, PORT))
                    
                    # No UDP, o sendto retorna imediatamente. O tempo total de envio é o que conta.
                    end_time = time.time()
                    total_time = end_time - start_time
                    
                    print(f"[SISTEMA] Envio de {size_bytes} bytes concluído em {total_time:.4f} segundos.")
                    print(f"[SISTEMA] Aguardando confirmação do servidor (pode aparecer acima).")
                    
                except ValueError:
                    print("[SISTEMA] Uso: /bench <tamanho_em_bytes>")
                except Exception as e:
                    print(f"[ERRO] Falha no benchmark: {e}")
            
            # 4. Mensagem normal
            else:
                # Envia a mensagem formatada com o nickname (o servidor usa o endereço para identificar)
                full_message = f"[{NICKNAME}] {message}"
                client_socket.sendto(full_message.encode('utf-8'), (HOST, PORT))

        except EOFError:
            print("\n[SISTEMA] Desconectando...")
            client_socket.sendto(f"/sair".encode('utf-8'), (HOST, PORT))
            break
        except Exception as e:
            print(f"[ERRO] Erro ao enviar mensagem: {e}")
            break

def start_client():

    try:
        print(f"[SISTEMA] Conectando ao servidor UDP em {HOST}:{PORT}")
        
        # Inicia a thread de recebimento
        receive_thread = threading.Thread(target=receive_messages)
        receive_thread.daemon = True
        receive_thread.start()
        
        send_messages()

    except Exception as e:
        print(f"[ERRO] Ocorreu um erro: {e}")
    finally:
        client_socket.close()
        print("[SISTEMA] Cliente encerrado.")

if __name__ == "__main__":
    start_client()