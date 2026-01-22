# trabalho_final/tcp/client_tcp.py
import socket
import threading
import sys
import time
import base64
import os

# Configurações do Cliente
HOST = '192.168.15.14' 
PORT = 5000   
NICKNAME = "Cliente" 

def receive_messages(client_socket):
    while True:
        try:
            # Recebe dados do servidor
            data = client_socket.recv(4096)
            if not data:
                # Se não houver dados, a conexão foi fechada pelo servidor
                print("\n[SISTEMA] Conexão perdida com o servidor.")
                os._exit(0) # Encerra o processo
            
            message = data.decode('utf-8')
            
            # Verifica se a mensagem é um benchmark de confirmação
            if message.startswith("[SISTEMA] Benchmark de"):
                continue
            
            # Exibe a mensagem recebida
            print(f"\n{message}\n> ", end="", flush=True)

        except ConnectionResetError:
            print("\n[SISTEMA] O servidor fechou a conexão.")
            os._exit(0)
        except Exception as e:
            # print(f"[ERRO] Erro ao receber mensagem: {e}")
            os._exit(0)

def send_messages(client_socket):
    global NICKNAME
    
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
                client_socket.sendall(f"[{NICKNAME}] /sair".encode('utf-8'))
                print("[SISTEMA] Desconectando...")
                client_socket.close()
                break
            
            # 2. Comando /nick
            elif message.lower().startswith('/nick '):
                # Extrai o novo nickname
                new_nick = message[6:].strip()
                if new_nick:
                    # Notifica o servidor e os demais clientes sobre a mudança
                    client_socket.sendall(f"[{NICKNAME}] mudou o nome para [{new_nick}]".encode('utf-8'))
                    NICKNAME = new_nick
                    print(f"[SISTEMA] Seu nome agora é: {NICKNAME}")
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
                        
                    print(f"[SISTEMA] Iniciando benchmark TCP de {size_bytes} bytes...")
                    data_to_send = b'a' * size_bytes
                    encoded_data = base64.b64encode(data_to_send).decode('utf-8')
                    command_message = f"/bench {size_bytes} {encoded_data}"
                    start_time = time.time()
                    client_socket.sendall(command_message.encode('utf-8'))
                    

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
                # Envia a mensagem formatada com o nickname
                # ADICIONA \n NO FINAL PARA O ESP32 LER
                full_message = f"[{NICKNAME}] {message}\n" 
                client_socket.sendall(full_message.encode('utf-8'))

        except EOFError:
            # Usuário pressionou Ctrl+D
            print("\n[SISTEMA] Desconectando...")
            client_socket.close()
            break
        except Exception as e:
            print(f"[ERRO] Erro ao enviar mensagem: {e}")
            break

def start_client():
    """
    Inicia o cliente TCP.
    """
    try:
        # Cria o socket TCP
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        # Conecta ao servidor
        client.connect((HOST, PORT))
        
        print(f"[SISTEMA] Conectado ao servidor em {HOST}:{PORT}")
        
        # Inicia a thread de recebimento
        receive_thread = threading.Thread(target=receive_messages, args=(client,))
        receive_thread.daemon = True
        receive_thread.start()
        
        # Inicia a thread de envio (principal)
        send_messages(client)

    except ConnectionRefusedError:
        print(f"[ERRO] Conexão recusada. Verifique se o servidor está ativo em {HOST}:{PORT}.")
    except Exception as e:
        print(f"[ERRO] Ocorreu um erro: {e}")
    finally:
        print("[SISTEMA] Cliente encerrado.")

if __name__ == "__main__":
    start_client()
