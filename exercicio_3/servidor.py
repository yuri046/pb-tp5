import socket
import ssl

# é o Ip da minha vm
IP = '10.0.2.15' 
PORTA = 8443

contexto = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
contexto.load_cert_chain(certfile='certificado.pem', keyfile='chave.pem')

servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
servidor.bind((IP, PORTA))
servidor.listen(5)

print(f"============ Servidor TLS escutando na porta {PORTA} ===============")

try:
    while True:
        cliente, endereco = servidor.accept()

        with contexto.wrap_socket(cliente, server_side=True) as conexao:
            print('####### Conexão bem sucedida #######')

            mensagem = conexao.recv(1024).decode()
            print('[servidor] Comando Seguro Recebido:', mensagem)

        
except Exception as e:
    print("Erro:", e)
finally:
    print("Fechando servidor...")
    servidor.close()