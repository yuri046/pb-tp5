import socket 
import ssl 

IP = '10.0.2.15'
PORTA = 8443

contexto = ssl.create_default_context()
contexto.check_hostname = False
contexto.verify_mode = ssl.CERT_NONE

try:
    with socket.create_connection((IP, PORTA)) as sock:
        with contexto.wrap_socket(sock, server_hostname='localhost') as tls:
            tls.sendall('AUTH_TOKEN:XYZ123:CMD:REBOOT_SERVER'.encode())
            print('Mensagem enviada com sucesso')
except Exception as e:
    print("Erro:", e)
